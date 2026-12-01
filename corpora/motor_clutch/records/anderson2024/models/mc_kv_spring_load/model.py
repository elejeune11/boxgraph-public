# Stochastic motor-clutch model of Chan and Odde (2008), Eqs. 1-5 of its SOM, with the substrate
# spring replaced by a Kelvin-Voigt element (spring ks in parallel with dashpot cs), as the paper
# describes in words. Reading taken here: Chan's force-velocity relation is kept as printed,
# vfilament = vu (1 - ks xs / Fstall), so the motors feel the substrate's spring force only;
# the dashpot acts on the substrate position. Units: nm, pN, s; retrograde positive inside the
# code; the substrate position is returned with the sign of Fig. 2 (toward the cell negative), in um.
import numpy as np


def simulate(i, t_end, settings):
    dt = float(settings["dt"])
    rng = np.random.default_rng(int(settings["seed"]))
    n = int(round(i["nc"]))
    Fstall = i["nm"] * i["Fm"]
    kon, koff, kc, Fb = i["kon"], i["koff"], i["kc"], i["Fb"]
    ks, cs, vu = i["ks"], i["cs"], i["vu"]
    bound = np.zeros(n, dtype=bool)
    x = np.zeros(n)          # actin-side end of each clutch
    xs = 0.0                 # substrate position (retrograde positive)
    p_on = 1.0 - np.exp(-kon * dt)
    n_steps = int(np.ceil(t_end / dt))
    rec = np.zeros(n_steps + 1)
    rand = rng.random
    with np.errstate(over="ignore", invalid="ignore"):
        for k in range(n_steps):
            # association: a newly engaged clutch starts unstretched
            new = (~bound) & (rand(n) < p_on)
            x[new] = xs
            bound |= new
            nb = int(bound.sum())
            F0 = kc * (x - xs)
            S = float(F0[bound].sum()) / kc if nb else 0.0
            v = vu * (1.0 - ks * xs / Fstall)       # Chan Eq. 3 with Fstall = nm Fm (Eq. 4)
            # Kelvin-Voigt substrate, implicit: cs d/dt + ks (xs + d) = kc sum(x_i + v dt - xs - d)
            a = kc * nb
            d = (kc * S + a * v * dt - ks * xs) / (cs / dt + ks + a)
            x[bound] += v * dt
            xs += d
            # dissociation over the step at koff* = koff exp(Fc/Fb), the force rising linearly
            F1 = kc * (x - xs)
            dF = (F1 - F0) / Fb
            e0 = np.exp(F0 / Fb)
            H = np.where(np.abs(dF) > 1e-9, koff * dt * (np.exp(F1 / Fb) - e0) / np.where(dF == 0, 1, dF), koff * dt * e0)
            off = bound & (rand(n) < 1.0 - np.exp(-H))
            bound &= ~off
            rec[k + 1] = xs
    return rec, dt


def run(inputs, settings):
    t_end = float(inputs["t"])
    rec, dt = simulate(inputs, t_end, settings)
    times = np.arange(len(rec)) * dt
    xs = float(np.interp(t_end, times, -rec / 1000.0))
    # loading speed: slope of a straight line fitted to the displacement over [0, t]
    slope = np.polyfit(times[times <= t_end], rec[times <= t_end], 1)[0]
    return {"xs": xs, "v_load": float(slope)}
