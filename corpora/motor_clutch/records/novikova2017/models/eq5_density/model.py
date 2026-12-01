"""P(x, t) from Eq. 5 as printed, integrated exactly as telegraph_eq5 (centred three-level scheme,
Courant number 1, dx = v_c dt), from P(x, 0) = delta(x) on one site and d_t P(x, 0) = 0.

From a delta on one site the mass at step n sits only on sites of the parity of n, so the density
at x is the mass on the two sites around x divided by 2 dx. Outputs P at the single position x.
"""
import numpy as np


def _lam(x, lo, hi, x_lo, x_hi):
    f = np.clip((x - x_lo) / (x_hi - x_lo), 0.0, 1.0)
    return lo + (hi - lo) * f


def _lap(P):
    out = -2.0 * P
    out[1:] += P[:-1]
    out[:-1] += P[1:]
    return out


def profile(inputs, settings):
    vc, T = inputs["vc"], inputs["t"]
    dt = float(settings["dt"])
    steps = int(round(T / dt))
    m = steps + 2
    x = np.arange(-m, m + 1) * vc * dt
    ld = _lam(x, inputs["lam_soft"], inputs["lam_stiff"], inputs["x_lo"], inputs["x_hi"]) * dt
    P0 = np.zeros(x.size)
    P0[m] = 1.0
    P1 = P0 + 0.5 * _lap(P0)
    if steps == 0:
        P1 = P0
    for _ in range(steps - 1):
        P2 = (2.0 * P1 - (1.0 - ld) * P0 + _lap(P1)) / (1.0 + ld)
        P0, P1 = P1, P2
    return x, P1, vc * dt, m


def run(inputs, settings):
    x, P, dx, m = profile(inputs, settings)
    i = m + int(np.floor(inputs["x"] / dx))
    if i < 0 or i + 1 >= P.size:  # beyond x = +- v_c t the scheme has not reached
        return {"P": 0.0}
    return {"P": float((P[i] + P[i + 1]) / (2.0 * dx))}
