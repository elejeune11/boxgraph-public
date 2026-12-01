"""SI S5: stationary substrate force of stochastic linkers only, f_s,i^* = alpha_1 v_beta r_on log r/(r_on + r),
in units of alpha_1 v_beta, at the dimensionless retrograde velocity v_r bar = r log r (Eq. S2)."""
import math

from scipy.optimize import brentq


def run(inputs, settings):
    v, ron = inputs["vr"], inputs["ron"]
    if v <= 0:
        return {"fs": 0.0}
    r = brentq(lambda r: r * math.log(r) - v, 1.0, max(10.0, 2 * v + 10), xtol=1e-14, rtol=1e-14)
    return {"fs": ron * math.log(r) / (ron + r)}
