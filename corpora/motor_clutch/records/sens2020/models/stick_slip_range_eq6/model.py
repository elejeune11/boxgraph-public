"""Eq. 6: the static elastic protrusion is unstable (Hopf) when
alpha_1bar/alpha_1,0^*(r_p) - 1 > k_sigma bar/(r_on + r_p). The range of r_p where this holds
is mapped to polymerization velocities v_p = v_beta r_p log r_p.
"""
import math

import numpy as np
from scipy.optimize import brentq


def _g(rp, ron, a1, ks):
    lr = math.log(rp)
    den = rp * lr - rp - ron
    if den <= 0:  # alpha_1,0^* is not positive: Eq. 6 cannot hold
        return -1.0
    a_star = rp * (rp + ron) ** 2 * (lr + 1.0) / (ron * den)
    return a1 / a_star - 1.0 - ks / (ron + rp)


def run(inputs, settings):
    ron, a1, ks = inputs["ron"], inputs["a1bar"], inputs["ksbar"]
    rs = np.logspace(0.0, math.log10(float(settings.get("r_max", 1e6))), int(settings.get("n_grid", 200000)))[1:]
    g = np.array([_g(r, ron, a1, ks) for r in rs])
    roots = []
    for i in np.where(np.diff(np.sign(g)) != 0)[0]:
        roots.append(brentq(_g, rs[i], rs[i + 1], args=(ron, a1, ks), xtol=1e-13, rtol=1e-13))
    nan = float("nan")
    if len(roots) < 2:
        return {"vp_lo": nan, "vp_hi": nan}
    vb = inputs["vbeta"]
    return {"vp_lo": vb * roots[0] * math.log(roots[0]), "vp_hi": vb * roots[-1] * math.log(roots[-1])}
