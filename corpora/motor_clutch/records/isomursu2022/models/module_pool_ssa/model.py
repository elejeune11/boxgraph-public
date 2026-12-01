# One motor-clutch module of the CMS standing in for the whole cell (reader's stand-in, see
# model.yaml `reconstructed`). The module draws its motors and clutches as an equal share of the
# cell's totals over n_mod modules, capped at the module maxima: nm = min(n*m, Nm/n_mod),
# nc = min(n*c, Nc/n_mod).
# Direct Gillespie method (Supplementary Note 2): one exponential waiting time from the total rate,
# one uniform number to pick the event. Free clutches bind at kon; engaged clutch i unbinds at
# k*off exp(Fi/Fb) with Fi = kc xi (Eq. S1), capped at koff_cap (the paper's 100 1/s cap).
# The F-actin flows back at vm = v*m (1 - Fs/(nm Fm)) (Eq. S2) with Fs the summed clutch force
# (Eq. S3), which in the module force balance equals the substrate force ks xs. Per event: rates,
# waiting time, flow over the waiting time (engaged clutches carried back), event, force balance
# kc sum(xc_i - xs) = ks xs. A newly bound clutch starts unstretched (at xs).
# Units: nm, pN, s. Retrograde direction positive.
import math

import numpy as np


def simulate(inputs, settings):
    nm = min(inputs["nm_max"], inputs["Nm"] / inputs["n_mod"])
    nc = int(round(min(inputs["nc_max"], inputs["Nc"] / inputs["n_mod"])))
    Fm, vm = inputs["Fm"], inputs["vm"]
    kon, koff, Fb, kc, ks = inputs["kon"], inputs["koff"], inputs["Fb"], inputs["kc"], inputs["ks"]
    cap = float(settings["koff_cap"])
    t_total = float(settings["t_total"])
    t_skip = float(settings["t_skip"])
    rng = np.random.default_rng(int(settings["seed"]))
    bound = np.zeros(nc, dtype=bool)
    x = np.zeros(nc)
    xs = 0.0
    t = 0.0
    v_int = 0.0
    F_int = 0.0
    T_int = 0.0
    stall = nm * Fm
    while t < t_total:
        stretch = x[bound] - xs
        offr = np.minimum(koff * np.exp(np.minimum(kc * stretch / Fb, 50.0)), cap)
        n_b = int(bound.sum())
        R_off = float(offr.sum())
        R = R_off + kon * (nc - n_b)
        dt = -math.log(rng.random()) / R if R > 0 else t_total - t
        dt = min(dt, t_total - t)
        v = max(0.0, vm * (1.0 - ks * xs / stall))
        if t + dt > t_skip:
            w = t + dt - max(t, t_skip)
            v_int += v * w
            F_int += ks * xs * w
            T_int += w
        t += dt
        if t >= t_total:
            break
        x[bound] += v * dt
        u = rng.random() * R
        if u < R_off:
            idx = np.flatnonzero(bound)
            j = int(np.searchsorted(np.cumsum(offr), u, side="right"))
            bound[idx[min(j, len(idx) - 1)]] = False
        else:
            idx = np.flatnonzero(~bound)
            j = int((u - R_off) / kon)
            i = idx[min(j, len(idx) - 1)]
            bound[i] = True
            x[i] = xs
        nb = int(bound.sum())
        xs = kc * float(x[bound].sum()) / (ks + nb * kc) if nb else 0.0
    T = T_int if T_int > 0 else 1.0
    return {"F_trac": F_int / T, "v_flow": v_int / T}


def run(inputs, settings):
    return simulate(inputs, settings)
