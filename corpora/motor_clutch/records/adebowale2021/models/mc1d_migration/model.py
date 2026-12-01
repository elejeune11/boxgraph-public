"""1D Monte Carlo motor-clutch model of cell migration on an SLS substrate.

Supplementary Notes, SI pp. 31-35 (Eqs. 6-13 and Steps 1-7), parameters of
Supplementary Table 4.  The cell is two motor-clutch modules, the left (-) and
right (+) ends, joined through the myosin at the cell centre.

Units: pN, nm, s.  Port units are the declared ones (outputs are converted).

Per time step dt, for each end (Steps 2-7):
  Step 2  each free clutch binds with probability 1 - exp(-ron dt) (new bond:
          zero stretch, xc = xs); each bound clutch unbinds with probability
          1 - exp(-roff dt), roff = roff0 exp(Fc/Fb), Fc = kc (xc - xs)  (Eq. 6)
  Step 3  substrate: SLS, Eq. 8, written as a long-term spring kl in parallel
          with a Maxwell arm (ka, eta):  Fs = kl xs + ka (xs - xd),
          eta dxd/dt = ka (xs - xd), with Fs = kc sum_bound (xc - xs) (Eq. 9);
          eta = tau_s ka (SI p. 32: tau_s = eta/ka)
  Step 4  retrograde flows Vr+ and Vr- from the two equations of Step 4:
            kc sum(xc+ + Vr+ dt - xs+) = kc sum(xc- + Vr- dt - xs-)
            FM (1 - (Vr+ + Vr-)/(2 vu)) = kc sum(xc+ + Vr+ dt - xs+)
          with FM = nm Fm (Eqs. 10-11).  An end with no bound clutch carries
          no force, so the myosin force is zero and the other end's clutches
          are unloaded in that step (the catastrophic release).
  Step 5  Vm = (Vr- - Vr+)/2 (Eq. 12)
  Step 6  bound clutches move with the actin: xc += Vr dt (Eq. 7)
  Step 7  D += Vm dt (Eq. 13)
Filopodia (SI p. 34): each end is a filopodium; its lifetime is the time from
the first engagement of clutches (bound number rising from 0) to the breakage
of the whole cluster (bound number back to 0); its length is the integral of
Vf = Vp - Vr - Vm over that time (Vp - Vr + Vm at the left end, the reader's
mirror of the printed right-end form).  Episodes shorter than `min_lifetime`
are not counted (reader's choice): right after a breakage a new cluster often
forms and fails again within a few seconds, while a stable cluster lasts
minutes; the episode lifetimes fall in two groups, below about 5 s and above
about 30 s, and any threshold between them gives the same filopodia.  Only
episodes that end within the run are counted (the first starts at t = 0 from
all clutches free).
Bond lifetime (Fig. 5l): time from the binding of a single clutch to its
unbinding, averaged over all bonds that broke during the run.
"""
import math

import numpy as np


def _simulate(p, s):
    dt = float(s["dt"])
    nsteps = int(round(float(s["t_max"]) / dt))
    C = int(s["n_cells"])
    N = int(round(p["nc"]))
    rng = np.random.default_rng(int(s["seed"]))
    kc, Fb, roff0 = p["kc"], p["Fb"], p["roff0"]
    ka, kl = p["ka"], p["kl"]
    eta = p["tau_s"] * ka
    FM = p["nm"] * p["Fm"]
    vu, Vp = p["vu"], p["Vp"]
    p_on = 1.0 - math.exp(-p["ron"] * dt)

    bound = np.zeros((C, 2, N), bool)
    xc = np.zeros((C, 2, N))
    t_att = np.zeros((C, 2, N))
    xs = np.zeros((C, 2))
    xd = np.zeros((C, 2))
    D = np.zeros(C)
    life_sum = np.zeros(C)
    life_n = np.zeros(C)
    ep_on = np.zeros((C, 2), bool)       # an episode (filopodium) is running
    min_life = float(s["min_lifetime"])
    ep_t0 = np.zeros((C, 2))
    ep_len = np.zeros((C, 2))
    fil_life, fil_len = [], []
    rec_every = max(1, int(round(float(s.get("record_dt", 10.0)) / dt)))
    traj = []
    sign = np.array([1.0, -1.0])         # index 0: right (+) end, 1: left (-) end
    block = 500
    for b0 in range(0, nsteps, block):
        U = rng.random((min(block, nsteps - b0), C, 2, N))
        for j in range(U.shape[0]):
            t = (b0 + j) * dt
            u = U[j]
            # Step 2: unbinding and binding
            Fc = kc * (xc - xs[..., None])
            p_off = -np.expm1(-roff0 * np.exp(np.minimum(Fc / Fb, 700.0)) * dt)
            off = bound & (u < p_off)
            on = (~bound) & (u < p_on)
            if off.any():
                life_sum += ((t - t_att) * off).sum(axis=(1, 2))
                life_n += off.sum(axis=(1, 2))
            bound = (bound & ~off) | on
            t_att = np.where(on, t, t_att)
            # Step 3: substrate (new bonds attach at the current substrate position)
            xc = np.where(on, xs[..., None], xc)
            nb = bound.sum(axis=2)
            sxc = (xc * bound).sum(axis=2)
            xs = (kc * sxc + ka * xd) / (kc * nb + kl + ka)
            xd = xd + dt * ka * (xs - xd) / eta
            S = sxc - nb * xs                   # sum of stretches, nm
            # Step 4: retrograde flows
            a = kc * nb * dt
            has = nb > 0
            inv = np.where(has, 1.0 / np.where(has, a, 1.0), 0.0)
            both = has[:, 0] & has[:, 1]
            F = np.where(both,
                         (2 * vu + kc * S[:, 0] * inv[:, 0] + kc * S[:, 1] * inv[:, 1])
                         / (inv[:, 0] + inv[:, 1] + 2 * vu / FM + (~both)),
                         0.0)
            Vr = np.where(has, (F[:, None] - kc * S) * inv, 0.0)
            # an end without clutches takes the rest of the sliding: (Vr+ + Vr-)/2 = vu (1 - F/FM)
            tot = 2 * vu * (1.0 - F / FM)
            only0 = has[:, 0] & ~has[:, 1]
            only1 = has[:, 1] & ~has[:, 0]
            none = ~has[:, 0] & ~has[:, 1]
            Vr[:, 1] = np.where(only0, tot - Vr[:, 0], Vr[:, 1])
            Vr[:, 0] = np.where(only1, tot - Vr[:, 1], Vr[:, 0])
            Vr[:, 0] = np.where(none, vu, Vr[:, 0])
            Vr[:, 1] = np.where(none, vu, Vr[:, 1])
            # Step 5: migration velocity (+ to the right)
            Vm = (Vr[:, 1] - Vr[:, 0]) / 2.0
            # Step 6: bound clutches move with the actin
            xc = xc + (Vr * dt)[..., None] * bound
            # Step 7
            D = D + Vm * dt
            # filopodia episodes
            Vf = Vp - Vr - sign[None, :] * Vm[:, None]
            start = has & ~ep_on
            ep_t0 = np.where(start, t, ep_t0)
            ep_len = np.where(start, 0.0, ep_len)
            ep_on = ep_on | has
            ep_len = ep_len + np.where(ep_on, Vf * dt, 0.0)
            stop = ep_on & ~has
            if stop.any():
                for c, e in zip(*np.nonzero(stop)):
                    if t - ep_t0[c, e] >= min_life:
                        fil_life.append(t - ep_t0[c, e])
                        fil_len.append(ep_len[c, e])
                ep_on = ep_on & ~stop
            if (b0 + j) % rec_every == 0:
                traj.append(D.copy())
    return life_sum, life_n, fil_life, fil_len, np.array(traj)


def msd(traj, lag_steps):
    """Time-averaged MSD over all windows of every cell (traj: records x cells), nm^2."""
    if lag_steps < 1 or lag_steps >= traj.shape[0]:
        return float("nan")
    d = traj[lag_steps:] - traj[:-lag_steps]
    return float(np.mean(d ** 2))


PARAMS = ("nm", "nc", "Fm", "Fb", "ron", "roff0", "kc", "vu", "Vp", "ka", "kl", "tau_s")


def simulate(inputs, settings):
    return _simulate({k: float(inputs[k]) for k in PARAMS}, settings)


def summarize(life_sum, life_n, fil_life, fil_len):
    per_cell = life_sum / np.maximum(life_n, 1)
    return {
        "tau_f": float(np.mean(per_cell)),
        "fil_lifetime": float(np.median(fil_life)) / 60.0 if fil_life else float("nan"),
        "fil_length": float(np.median(fil_len)) / 1000.0 if fil_len else float("nan"),
        "n_filopodia": float(len(fil_life)),
    }


def run(inputs, settings):
    life_sum, life_n, fil_life, fil_len, _ = simulate(inputs, settings)
    return summarize(life_sum, life_n, fil_life, fil_len)
