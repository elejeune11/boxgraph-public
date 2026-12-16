# zeta(r) = s delta Ai(r/l)/Ai(0) with l = R^(1/3) lc^(2/3) (s = +1 as printed).
# The paper plots the "curvature" C of this profile (Fig. 3(b)) without a formula; it is taken
# here as the curvature of the plane curve zeta(r): C = zeta'' / (1 + zeta'^2)^(3/2), using Ai'' = x Ai.
from scipy.special import airy

SIGN = 1.0


def profile(inputs, sign):
    d, R, lc, r = inputs["delta"], inputs["R"], inputs["lc"], inputs["r"]
    ell = R ** (1.0 / 3.0) * lc ** (2.0 / 3.0)
    x = r / ell
    ai, aip, _, _ = airy(x)
    a0 = airy(0.0)[0]
    z = sign * d * ai / a0
    zp = sign * d * aip / (ell * a0)
    zpp = sign * d * x * ai / (ell ** 2 * a0)
    return {"zeta": float(z), "C": float(zpp / (1.0 + zp ** 2) ** 1.5)}


def run(inputs, settings):
    return profile(inputs, SIGN)
