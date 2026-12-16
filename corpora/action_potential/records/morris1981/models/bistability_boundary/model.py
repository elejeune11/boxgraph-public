# Boundary of the bistable region of the (gK, gCa) parameter map (Fig. 12b): the singular points of
# Eq. 9 (equivalently of Eq. 1) are the voltages where the V nullcline meets N = N_inf(V) (Eq. 11):
#   F(V) = I - gL (V - VL) - gCa M_inf(V) (V - VCa) - gK N_inf(V) (V - VK) = 0.
# Three singular points (two stable nodes and a saddle) make the system bistable (p. 18). For the
# given gK this returns the smallest gCa in [0, gca_max] at which F has three roots, found on a
# voltage grid (v_min..v_max, step dv) and refined by bisection to gca_tol. If no gCa in the range
# gives three roots the output is gca_max (no boundary in the range): the caller reads that as such.
import numpy as np


def xinf(V, Vh, Vs):
    return 0.5 * (1.0 + np.tanh((V - Vh) / Vs))


def n_roots(p, gca, V):
    F = (p["I"] - p["gL"] * (V - p["VL"]) - gca * xinf(V, p["V1"], p["V2"]) * (V - p["VCa"])
         - p["gK"] * xinf(V, p["V3"], p["V4"]) * (V - p["VK"]))
    s = np.sign(F)
    s = s[s != 0]
    return int(np.count_nonzero(s[1:] != s[:-1]))


def run(inputs, settings):
    p = inputs
    V = np.arange(settings["v_min"], settings["v_max"] + settings["dv"] / 2, settings["dv"])
    hi_g = float(settings["gca_max"])
    grid = np.linspace(0.0, hi_g, int(settings["gca_steps"]) + 1)
    first = None
    for g in grid:
        if n_roots(p, g, V) >= 3:
            first = g
            break
    if first is None:
        return {"gCa": hi_g}
    lo, hi = max(first - grid[1], 0.0), first
    if n_roots(p, lo, V) >= 3:
        return {"gCa": float(lo)}
    while hi - lo > settings["gca_tol"]:
        mid = 0.5 * (lo + hi)
        if n_roots(p, mid, V) >= 3:
            hi = mid
        else:
            lo = mid
    return {"gCa": float(0.5 * (lo + hi))}
