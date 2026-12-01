"""P(x, t) of the discrete walker of Eqs. 3-4, iterated exactly as walker_eqs34 (master equations on
the lattice x_i = i v_c Dt), from rho+ = rho- = 1/2 at the origin.

The mass at step n sits only on sites of the parity of n, so the density at x is the mass on the
two sites around x divided by 2 Dx (Dx = v_c Dt): the walker's histogram with bins two sites wide.
Outputs P at the single position x.
"""
import numpy as np


def _lam(x, lo, hi, x_lo, x_hi):
    f = np.clip((x - x_lo) / (x_hi - x_lo), 0.0, 1.0)
    return lo + (hi - lo) * f


def profile(inputs, settings):
    vc, Dt, T = inputs["vc"], inputs["Dt"], inputs["t"]
    steps = int(round(T / Dt))
    m = steps + 2
    x = np.arange(-m, m + 1) * vc * Dt
    a = _lam(x, inputs["lam_soft"], inputs["lam_stiff"], inputs["x_lo"], inputs["x_hi"]) * Dt
    rp = np.zeros(x.size)
    rm = np.zeros(x.size)
    rp[m] = rm[m] = 0.5
    for _ in range(steps):
        sp = (1.0 - a) * rp + a * rm
        sm = a * rp + (1.0 - a) * rm
        rp = np.zeros_like(sp)
        rm = np.zeros_like(sm)
        rp[1:] = sp[:-1]
        rm[:-1] = sm[1:]
    return x, rp + rm, vc * Dt, m


def run(inputs, settings):
    x, P, dx, m = profile(inputs, settings)
    i = m + int(np.floor(inputs["x"] / dx))
    if i < 0 or i + 1 >= P.size:  # beyond x = +- v_c t no walker has arrived
        return {"P": 0.0}
    return {"P": float((P[i] + P[i + 1]) / (2.0 * dx))}
