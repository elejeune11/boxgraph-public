"""Eq. 3 as a curve in dimensionless form (SI p. 12): f_f* bar = r log r + alpha_1 bar r_on/(r_on + r) log r,
at the dimensionless retrograde velocity v_r bar = r log r (Eq. S2). r is found from v_r bar (r log r is
increasing for r >= 1)."""
import math

from scipy.optimize import brentq


def run(inputs, settings):
    v, ron, a1 = inputs["vr"], inputs["ron"], inputs["a1bar"]
    if v <= 0:
        return {"ff": 0.0}
    r = brentq(lambda r: r * math.log(r) - v, 1.0, max(10.0, 2 * v + 10), xtol=1e-14, rtol=1e-14)
    lr = math.log(r)
    return {"ff": r * lr + a1 * ron / (ron + r) * lr}
