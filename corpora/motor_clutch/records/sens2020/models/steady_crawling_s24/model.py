"""Eq. S24 (SI S5.2), cell with internal friction: steady crawling with
r1 log r1 + r2 log r2 = 2 v_p bar and log r1/(r1 + r_on) = log r2/(r2 + r_on), r1 < r2,
and the crawling velocity as printed, v_cell bar = r2 log r2 - r1 log r1.

g(r) = log r/(r + r_on) rises to its maximum at r* = r_on/W(r_on/e) and then falls, so r1 < r* < r2.
A solution exists for v_p bar > r* log r* (Eq. S23); below that the cell does not crawl (v_cell = 0).
"""
import math

from scipy.optimize import brentq
from scipy.special import lambertw


def _g(r, ron):
    return math.log(r) / (r + ron)


def solve(vp, ron):
    rs = ron / float(lambertw(ron / math.e).real)
    if vp <= rs * math.log(rs):
        return None
    gmax = _g(rs, ron)

    def r2_of(r1):
        target = _g(r1, ron)
        if target >= gmax:
            return rs
        hi = rs * 2
        while _g(hi, ron) > target:
            hi *= 2
        return brentq(lambda r: _g(r, ron) - target, rs, hi, xtol=1e-14, rtol=1e-14)

    def h(r1):
        r2 = r2_of(r1)
        return r1 * math.log(r1) + r2 * math.log(r2) - 2 * vp

    r1 = brentq(h, 1.0 + 1e-12, rs * (1 - 1e-12), xtol=1e-14, rtol=1e-14)
    return r1, r2_of(r1)


def run(inputs, settings):
    got = solve(inputs["vp"], inputs["ron"])
    if got is None:
        return {"vcell": 0.0}
    r1, r2 = got
    return {"vcell": r2 * math.log(r2) - r1 * math.log(r1)}
