# Eq. 9: lam^-3 - lam = (3/(2 pi)) V/Vc. The left side falls from +inf to 0 as lam goes from 0 to 1,
# so for V/Vc >= 0 there is one root in (0, 1]; it is found by bracketing (Brent).
import math

from scipy.optimize import brentq


def run(inputs, settings):
    c = 3.0 / (2.0 * math.pi) * inputs["V_over_Vc"]
    if c <= 0:
        return {"lam0_bar": 1.0}
    f = lambda lam: lam ** -3 - lam - c  # noqa: E731
    lo = min(1.0, 0.5 * c ** (-1.0 / 3.0))
    while f(lo) < 0:
        lo *= 0.5
    lam = brentq(f, lo, 1.0, xtol=settings.get("xtol", 1e-14), rtol=1e-14)
    return {"lam0_bar": lam}
