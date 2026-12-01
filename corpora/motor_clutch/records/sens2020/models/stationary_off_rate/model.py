import math

from scipy.optimize import brentq


def solve_rp(vpbar):
    """The root r > 1 of r log r = vpbar (r >= 1 since the off rate only increases under force)."""
    return brentq(lambda r: r * math.log(r) - vpbar, 1.0, max(3.0, vpbar + 3.0), xtol=1e-14, rtol=1e-14)


def run(inputs, settings):
    return {"rp": solve_rp(inputs["vpbar"])}
