"""Steady crawling of an elastic cell (Eq. 7 at steady state, SI S4.3, Fig. S5b): both ends feel the same
tension, so f(r1) = f(r2) with f(r) = (r + alpha_1 bar r_on/(r_on + r)) log r (Eq. 3), the cell length is
constant, r1 log r1 + r2 log r2 = 2 v_p bar, and the cell velocity is v_cell = (v1 - v2)/2 with
v_i = v_p - v_r,i, i.e. v_cell bar = (r2 log r2 - r1 log r1)/2 (p. 3).

The setting `branch` picks the type of state: 'AC' (front r1 on the sticking branch r < r_slip, rear r2
on the slipping branch r > r_stick), 'AB' (front sticking, rear on the unstable branch) or 'BC' (front
unstable, rear slipping). If no such state exists at this v_p bar the output is NaN.
"""
import math

import numpy as np
from scipy.optimize import brentq


def _f(r, ron, a1):
    return (r + a1 * ron / (ron + r)) * math.log(r)


def _dfdr(r, ron, a1):
    lr = math.log(r)
    return lr + 1.0 + a1 * ron * ((ron + r) / r - lr) / (ron + r) ** 2


def _r_of_v(v):
    return brentq(lambda r: r * math.log(r) - v, 1.0, max(10.0, 2 * v + 10), xtol=1e-14, rtol=1e-14)


def extrema(ron, a1):
    rs = np.logspace(0.0, 6.0, 200000)[1:]
    d = np.array([_dfdr(r, ron, a1) for r in rs])
    roots = [brentq(_dfdr, rs[i], rs[i + 1], args=(ron, a1), xtol=1e-13, rtol=1e-13)
             for i in np.where(np.diff(np.sign(d)) != 0)[0]]
    return roots[0], roots[1]


def run(inputs, settings):
    ron, a1, vp = inputs["ron"], inputs["a1bar"], inputs["vpbar"]
    branch = settings.get("branch", "AC")
    rsl, rst = extrema(ron, a1)
    v = lambda r: r * math.log(r)
    lo1, hi1 = {"AC": (1.0, rsl), "AB": (1.0, rsl), "BC": (rsl, rst)}[branch]
    lo2, hi2 = {"AC": (rst, 1e12), "AB": (rsl, rst), "BC": (rst, 1e12)}[branch]
    # r1 ranges over the part of its branch where v2 = 2 v_p - v1 falls in the rear's branch
    v1lo = max(v(lo1), 2 * vp - v(hi2))
    v1hi = min(v(hi1), 2 * vp - v(lo2))
    nan = float("nan")
    if v1lo >= v1hi:
        return {"vcell": nan}

    def h(v1):
        r1, r2 = _r_of_v(max(v1, 1e-300)) if v1 > 0 else 1.0, _r_of_v(2 * vp - v1)
        return _f(r1, ron, a1) - _f(r2, ron, a1)

    eps = 1e-9 * max(1.0, v1hi - v1lo)
    a, b = v1lo + eps, v1hi - eps
    xs = np.linspace(a, b, 400)
    hs = [h(x) for x in xs]
    for i in range(len(xs) - 1):
        if hs[i] == 0 or hs[i] * hs[i + 1] < 0:
            v1 = brentq(h, xs[i], xs[i + 1], xtol=1e-12, rtol=1e-14)
            return {"vcell": (2 * vp - v1 - v1) / 2.0}
    return {"vcell": nan}
