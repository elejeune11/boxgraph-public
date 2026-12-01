"""Integrate the paper's survival equation under a steady ramp f = rf t, take the rupture-force
density p(f) = k_eff(f) S(f)/rf, and find the loading rate at which its global maximum leaves
f = 0 for the high-impedance peak (bisection in log rf)."""

import math

import numpy as np


def _keff(k1, inv_toff, fbeta, f12, fcross, f):
    w = np.exp((f - fcross) / f12)
    return (k1 + inv_toff * np.exp(f / fbeta) * w) / (w + 1.0)


def _peak(k, cum, f, rf):
    logp = np.log(k) - cum / rf - math.log(rf)
    i = int(np.argmax(logp))
    return f[i], i


def run(inputs, settings):
    df = float(settings["df"])
    f = np.arange(0.0, float(settings["f_max"]) + df / 2, df)
    k = _keff(inputs["k1"], inputs["inv_toff"], inputs["fbeta"], inputs["f12"], inputs["fcross"], f)
    cum = np.concatenate(([0.0], np.cumsum(0.5 * (k[1:] + k[:-1]) * df)))  # integral of k_eff df
    lo, hi = math.log(float(settings["rf_min"])), math.log(float(settings["rf_max"]))
    if _peak(k, cum, f, math.exp(lo))[1] != 0 or _peak(k, cum, f, math.exp(hi))[1] == 0:
        return {"rf_switch": float("nan"), "f_after": float("nan")}
    tol = math.log1p(float(settings["rel_tol"]))
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if _peak(k, cum, f, math.exp(mid))[1] == 0:
            lo = mid
        else:
            hi = mid
    rf = math.exp(hi)
    return {"rf_switch": rf, "f_after": float(_peak(k, cum, f, rf)[0])}
