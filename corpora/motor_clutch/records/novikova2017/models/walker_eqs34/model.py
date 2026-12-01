"""Eqs. 3-4 iterated exactly on the lattice x_i = i v_c Dt, from rho+ = rho- = 1/2 at the origin.

lambda(x) is linear from lam_soft at x_lo to lam_stiff at x_hi and constant outside (Fig. 4 caption).
The densities are held as probability per lattice site, so P sums to 1.
"""
import numpy as np


def _lam(x, lo, hi, x_lo, x_hi):
    f = np.clip((x - x_lo) / (x_hi - x_lo), 0.0, 1.0)
    return lo + (hi - lo) * f


def run(inputs, settings):
    vc, Dt, T = inputs["vc"], inputs["Dt"], inputs["t"]
    steps = int(round(T / Dt))
    m = steps + 2
    x = np.arange(-m, m + 1) * vc * Dt
    a = _lam(x, inputs["lam_soft"], inputs["lam_stiff"], inputs["x_lo"], inputs["x_hi"]) * Dt
    rp = np.zeros(x.size)
    rm = np.zeros(x.size)
    rp[m] = rm[m] = 0.5
    for _ in range(steps):
        sp = (1.0 - a) * rp + a * rm  # leaves site x towards x + Dx
        sm = a * rp + (1.0 - a) * rm  # leaves site x towards x - Dx
        rp = np.zeros_like(sp)
        rm = np.zeros_like(sm)
        rp[1:] = sp[:-1]
        rm[:-1] = sm[1:]
    P = rp + rm
    return {"mean_x": float((x * P).sum()), "total": float(P.sum())}
