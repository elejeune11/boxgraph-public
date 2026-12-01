"""Lowest alpha_1 bar at which stick-slip is possible for some polymerization velocity (Fig. 2A,
Figs. S1a, S2a): the minimum over r_p of the right-hand side of Eq. S10 (= Eq. 6),
alpha_1 bar > r_p (r_on + r_p)(log r_p + 1)(k_sigma bar + r_on + r_p) / (r_on (r_p log r_p - r_p - r_on)),
over the r_p where the denominator is positive. For k_sigma bar -> 0 this is the boundary of Eq. S3.
"""
import math

import numpy as np
from scipy.optimize import brentq, minimize_scalar


def _rhs(rp, ron, ks):
    lr = math.log(rp)
    den = ron * (rp * lr - rp - ron)
    return rp * (ron + rp) * (lr + 1.0) * (ks + ron + rp) / den


def run(inputs, settings):
    ron, ks = inputs["ron"], inputs["ksbar"]
    # r_p where r_p log r_p - r_p - r_on = 0: the denominator vanishes there
    r0 = brentq(lambda r: r * math.log(r) - r - ron, math.e * (1 + 1e-12), 1e9)
    us = np.linspace(math.log(r0) + 1e-9, math.log(r0) + float(settings.get("log_span", 12.0)), int(settings.get("n_grid", 20000)))
    vals = np.array([_rhs(math.exp(u), ron, ks) for u in us])
    i = int(np.argmin(vals))
    lo, hi = us[max(i - 1, 0)], us[min(i + 1, len(us) - 1)]
    res = minimize_scalar(lambda u: _rhs(math.exp(u), ron, ks), bounds=(lo, hi), method="bounded",
                          options={"xatol": 1e-12})
    return {"a1min": float(min(res.fun, vals[i]))}
