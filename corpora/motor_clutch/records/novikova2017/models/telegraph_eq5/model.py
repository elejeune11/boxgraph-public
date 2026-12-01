"""Eq. 5 as printed, integrated by the centred three-level scheme with Courant number 1 (dx = v_c dt).

(P^{n+1} - 2P^n + P^{n-1})/dt^2 + 2 lambda (P^{n+1} - P^{n-1})/(2 dt) = v_c^2 (P_{i+1} - 2P_i + P_{i-1})/dx^2.
P(x, 0) = delta(x) is unit mass on the origin site; d_t P(x, 0) = 0 gives the first step
P^1 = P^0 + (1/2) (P^0_{i+1} - 2 P^0_i + P^0_{i-1}). The paper does not say how it integrated Eq. 5.
P is held as probability per site; the outputs are sums over sites.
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


def run(inputs, settings):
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
    return {"mean_x": float((x * P1).sum()), "total": float(P1.sum())}
