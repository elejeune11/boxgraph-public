"""Eqs. E2 integrated by Strang splitting: exact transport on the grid dx = v_c dt, and exact
relaxation of rho+ - rho- by exp(-2 lambda dt) (rho+ + rho- unchanged), half a step either side.
Initial condition rho+(x,0) = rho-(x,0) = delta(x)/2 (Erratum, Fig. 1 caption): mass 1/2 each on the origin site.
"""
import numpy as np


def _lam(x, lo, hi, x_lo, x_hi):
    f = np.clip((x - x_lo) / (x_hi - x_lo), 0.0, 1.0)
    return lo + (hi - lo) * f


def _relax(rp, rm, e):
    s = rp + rm
    d = (rp - rm) * e
    return 0.5 * (s + d), 0.5 * (s - d)


def run(inputs, settings):
    vc, T = inputs["vc"], inputs["t"]
    dt = float(settings["dt"])
    steps = int(round(T / dt))
    m = steps + 2
    x = np.arange(-m, m + 1) * vc * dt
    lam = _lam(x, inputs["lam_soft"], inputs["lam_stiff"], inputs["x_lo"], inputs["x_hi"])
    e_half = np.exp(-lam * dt)  # exp(-2 lambda dt/2)
    rp = np.zeros(x.size)
    rm = np.zeros(x.size)
    rp[m] = rm[m] = 0.5
    for _ in range(steps):
        rp, rm = _relax(rp, rm, e_half)
        rp = np.concatenate(([0.0], rp[:-1]))
        rm = np.concatenate((rm[1:], [0.0]))
        rp, rm = _relax(rp, rm, e_half)
    P = rp + rm
    return {"mean_x": float((x * P).sum()), "total": float(P.sum())}
