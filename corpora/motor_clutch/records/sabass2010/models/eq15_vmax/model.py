"""Eq. 15 as printed, k+* ~ (1 + 2 (6(g - ln v) + pi^2)/(6(g - ln v)^2 - pi^2)) v - 1,
solved for v = <v>* at a given k+*. The relation is stated for high binding rates: the
right-hand side has a pole at ln v = g + pi/sqrt(6), falls to a minimum, then rises with v;
the root is taken on that rising branch (nan if k+* is below the branch's minimum)."""
import math

from scipy import optimize

GAMMA_E = 0.57721566490153286


def kplus(v):
    a = GAMMA_E - math.log(v)
    return (1.0 + 2.0 * (6.0 * a + math.pi ** 2) / (6.0 * a * a - math.pi ** 2)) * v - 1.0


def run(inputs, settings):
    kp = inputs["kp"]
    lpole = GAMMA_E + math.pi / math.sqrt(6.0)
    m = optimize.minimize_scalar(lambda u: kplus(math.exp(u)), bounds=(lpole + 1e-3, lpole + 8.0),
                                 method="bounded", options={"xatol": 1e-10})
    lo = m.x
    if kplus(math.exp(lo)) > kp:
        return {"vmax": float("nan")}
    hi = lo + 1.0
    while kplus(math.exp(hi)) < kp:
        hi += 1.0
        if hi > 60:
            return {"vmax": float("nan")}
    lv = optimize.brentq(lambda u: kplus(math.exp(u)) - kp, lo, hi, xtol=1e-12)
    return {"vmax": math.exp(lv)}
