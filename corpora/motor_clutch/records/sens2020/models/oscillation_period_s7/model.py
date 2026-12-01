"""Period of the stick-slip limit cycle of an elastic protrusion, Eq. S7 (dimensionless, time in 1/k_off^0):
    n' = r_on - (r_on + r) n ;  r' = [k_sigma bar (v_p bar - r log r) - alpha_1 bar log r n'] / (log r + 1 + alpha_1 bar n/r).
Started next to the fixed point (r_p log r_p = v_p bar, n_p = r_on/(r_on + r_p)), integrated for t_max; the
period is the mean spacing of the last maxima of r once the transient has gone. If the fixed point is
stable (no sustained oscillation) the period is NaN.
"""
import math

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq


def _rhs(t, y, ron, a1, ks, vp):
    n, lr = y               # lr = log r keeps r positive
    r = math.exp(lr)
    dn = ron - (ron + r) * n
    dr = (ks * (vp - r * lr) - a1 * lr * dn) / (lr + 1.0 + a1 * n / r)
    return [dn, dr / r]


def run(inputs, settings):
    """Inputs r_on, alpha_1 bar, k_sigma bar and the stationary off rate r_p (v_p bar = r_p log r_p)."""
    rp = inputs["rp"]
    return period(inputs["ron"], inputs["a1bar"], inputs["ksbar"], rp * math.log(rp), rp, settings)


def rp_of(vp):
    return brentq(lambda r: r * math.log(r) - vp, 1.0 + 1e-12, 10 * vp + 10)


def period(ron, a1, ks, vp, rp, settings):
    t_max = float(settings.get("t_max", 400.0))
    npf = ron / (ron + rp)
    y0 = [npf * (1 - float(settings.get("kick", 0.05))), math.log(rp)]
    sol = solve_ivp(_rhs, (0.0, t_max), y0, args=(ron, a1, ks, vp), method="LSODA",
                    rtol=float(settings.get("rtol", 1e-9)), atol=1e-11, dense_output=True)
    t = np.linspace(t_max * 0.5, t_max, int(settings.get("n_out", 200000)))
    lr = sol.sol(t)[1]
    i = np.where((lr[1:-1] > lr[:-2]) & (lr[1:-1] >= lr[2:]))[0] + 1
    amp = lr.max() - lr.min()
    if len(i) < 3 or amp < 1e-3:
        return {"T": float("nan"), "invT": float("nan")}
    # refine each maximum with a parabola through three samples
    tm = []
    dt = t[1] - t[0]
    for k in i:
        a, b, c = lr[k - 1], lr[k], lr[k + 1]
        den = a - 2 * b + c
        tm.append(t[k] + (0.5 * (a - c) / den * dt if den != 0 else 0.0))
    T = float(np.mean(np.diff(tm)))
    return {"T": T, "invT": 1.0 / T}
