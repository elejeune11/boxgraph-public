# Stochastic motor-clutch model (Chan and Odde 2008; Bangasser et al. 2013) with the substrate
# spring replaced by a Kelvin-Voigt element (spring ks in parallel with dashpot cs), as the
# paper describes in words (Methods, "Motor Clutch Modeling"; Results p. 5; Fig. 2A; Table 1).
# Units: nm, pN, s. Retrograde direction positive inside the code; the substrate position is
# returned with the sign of Fig. 2 (pulled toward the cell = negative), in um.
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
    with np.errstate(over="ignore"):
        for k in range(n_steps):
            # association: a newly engaged clutch starts unstretched
            new = (~bound) & (rng.random(n) < p_on)
            x[new] = xs
            bound |= new
            # dissociation at the force-dependent off rate koff* = koff exp(Fc/Fb)
            Fc = kc * (x - xs)
            off = bound & (rng.random(n) < 1.0 - np.exp(-koff * np.exp(np.abs(Fc) / Fb) * dt))
            bound &= ~off
            nb = int(bound.sum())
            S = float((x[bound] - xs).sum()) if nb else 0.0
            # One implicit step for the actin velocity v and the substrate step d = xs' - xs:
            #   F' = kc (S + nb v dt - nb d)        clutch tension = load on the motors
            #   v  = vu (1 - F'/Fstall)             linear motor force-velocity relation
            #   cs d/dt + ks (xs + d) = F'          Kelvin-Voigt substrate
            a = kc * nb
            g = 1.0 / (cs / dt + ks)
            Fn = (kc * S + a * dt * vu + a * g * ks * xs) / (1.0 + a * dt * vu / Fstall + a * g)
            v = vu * (1.0 - Fn / Fstall)
            d = (Fn - ks * xs) * g
            x[bound] += v * dt
            xs += d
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
