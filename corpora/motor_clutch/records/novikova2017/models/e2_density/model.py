"""P(x, t) from Eqs. E2, integrated exactly as telegraph_e2 (Strang splitting: exact transport on the
grid dx = v_c dt, exact relaxation), from rho+ = rho- = delta(x)/2.

From a delta on one site the mass at step n sits only on sites of the parity of n, so the density
at x is the mass on the two sites around x divided by 2 dx (the local average over one parity
cell). Outputs P at the single position x; a sweep over x gives the profile.
"""
import numpy as np


def _lam(x, lo, hi, x_lo, x_hi):
    f = np.clip((x - x_lo) / (x_hi - x_lo), 0.0, 1.0)
    return lo + (hi - lo) * f


def _relax(rp, rm, e):
    s = rp + rm
    d = (rp - rm) * e
    return 0.5 * (s + d), 0.5 * (s - d)


def profile(inputs, settings):
    vc, T = inputs["vc"], inputs["t"]
    dt = float(settings["dt"])
    steps = int(round(T / dt))
    m = steps + 2
    x = np.arange(-m, m + 1) * vc * dt
    lam = _lam(x, inputs["lam_soft"], inputs["lam_stiff"], inputs["x_lo"], inputs["x_hi"])
    e_half = np.exp(-lam * dt)
    rp = np.zeros(x.size)
    rm = np.zeros(x.size)
    rp[m] = rm[m] = 0.5
    for _ in range(steps):
        rp, rm = _relax(rp, rm, e_half)
        rp = np.concatenate(([0.0], rp[:-1]))
        rm = np.concatenate((rm[1:], [0.0]))
        rp, rm = _relax(rp, rm, e_half)
    return x, rp + rm, vc * dt, m


def run(inputs, settings):
    x, P, dx, m = profile(inputs, settings)
    i = m + int(np.floor(inputs["x"] / dx))
    if i < 0 or i + 1 >= P.size:  # beyond x = +- v_c t no walker has arrived
        return {"P": 0.0}
    return {"P": float((P[i] + P[i + 1]) / (2.0 * dx))}
