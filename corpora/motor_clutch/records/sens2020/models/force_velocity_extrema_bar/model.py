"""Extrema of Eq. 3 in dimensionless form: f_f* bar = (r + alpha_1 bar r_on/(r_on + r)) log r, v_r bar = r log r.
v_slip bar and v_stick bar are the velocities of the local maximum and minimum (Fig. 2B, Fig. S5a,c);
for a monotonic curve (alpha_1 bar below the Eq. S3 threshold) both are undefined (NaN)."""
import math

import numpy as np
from scipy.optimize import brentq


def _dfdr(r, ron, a1):
    lr = math.log(r)
    return lr + 1.0 + a1 * ron * ((ron + r) / r - lr) / (ron + r) ** 2


def _f(r, ron, a1):
    return (r + a1 * ron / (ron + r)) * math.log(r)


def run(inputs, settings):
    ron, a1 = inputs["ron"], inputs["a1bar"]
    rs = np.logspace(0.0, math.log10(float(settings.get("r_max", 1e6))), int(settings.get("n_grid", 200000)))[1:]
    d = np.array([_dfdr(r, ron, a1) for r in rs])
    roots = [brentq(_dfdr, rs[i], rs[i + 1], args=(ron, a1), xtol=1e-13, rtol=1e-13)
             for i in np.where(np.diff(np.sign(d)) != 0)[0]]
    nan = float("nan")
    if len(roots) < 2:
        return {"vslip": nan, "vstick": nan, "fslip": nan, "fstick": nan}
    a, b = roots[0], roots[1]
    return {"vslip": a * math.log(a), "vstick": b * math.log(b), "fslip": _f(a, ron, a1), "fstick": _f(b, ron, a1)}
