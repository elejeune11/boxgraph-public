"""Eq. 3: ff*/(alpha_0 v_beta) = r log r + alpha_1bar r_on/(r_on + r) log r, with v_r/v_beta = r log r.

The 'r log r' term is written as r log r here: Eq. 3 prints alpha_0 v_beta (r + alpha_1bar r_on/(r_on+r)) log r,
and the SI (p. 12) prints the same in dimensionless form. v_slip and v_stick are the retrograde
velocities of the local maximum (f_slip) and minimum (f_stick) of this curve (Fig. 2B).
"""
import math

import numpy as np
from scipy.optimize import brentq


def _dfdr(r, ron, a1):
    lr = math.log(r)
    return lr + 1.0 + a1 * ron * ((ron + r) / r - lr) / (ron + r) ** 2


def _f(r, ron, a1):
    lr = math.log(r)
    return r * lr + a1 * ron / (ron + r) * lr


def run(inputs, settings):
    ron, a1 = inputs["ron"], inputs["a1bar"]
    rs = np.logspace(0.0, math.log10(float(settings.get("r_max", 1e6))), int(settings.get("n_grid", 200000)))[1:]
    d = np.array([_dfdr(r, ron, a1) for r in rs])
    roots = []
    for i in np.where(np.diff(np.sign(d)) != 0)[0]:
        roots.append(brentq(_dfdr, rs[i], rs[i + 1], args=(ron, a1), xtol=1e-13, rtol=1e-13))
    nan = float("nan")
    if len(roots) < 2:  # monotonic: no stick-slip
        return {"v_slip": nan, "v_stick": nan, "v_fmax": nan, "f_slip_density": nan}
    r_slip, r_stick = roots[0], roots[1]
    vb = inputs["vbeta"]
    f_slip = _f(r_slip, ron, a1) * inputs["scale"] * 1e-6  # N/m
    return {
        "v_slip": vb * r_slip * math.log(r_slip),
        "v_stick": vb * r_stick * math.log(r_stick),
        "v_fmax": vb * r_slip * math.log(r_slip),
        "f_slip_density": f_slip / (inputs["ll"] * 1e-6),
    }
