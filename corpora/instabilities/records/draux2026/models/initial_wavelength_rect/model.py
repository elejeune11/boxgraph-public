# V/Vc = mu V lambda_S/(rho g L h^2): mu cancels, so mu V (the abscissa of Fig. 1(e)) fixes V/Vc.
import math

from scipy.optimize import brentq


def _lam0_bar(v):
    # Eq. 9: lam^-3 - lam = (3/(2 pi)) V/Vc, one root in (0, 1]
    c = 3.0 / (2.0 * math.pi) * v
    f = lambda lam: lam ** -3 - lam - c  # noqa: E731
    lo = min(1.0, 0.5 * c ** (-1.0 / 3.0))
    while f(lo) < 0:
        lo *= 0.5
    return brentq(f, lo, 1.0, xtol=1e-14, rtol=1e-14)


def _lamS(E, nu, h, rho, g):
    B = E * h ** 3 / (12.0 * (1.0 - nu ** 2))
    return B, 2.0 * math.pi * (B / (rho * g)) ** 0.25


def run(inputs, settings):
    _, lamS = _lamS(inputs["E"], inputs["nu"], inputs["h"], inputs["rho"], inputs["g"])
    v = inputs["muV"] * lamS / (inputs["rho"] * inputs["g"] * inputs["L"] * inputs["h"] ** 2)
    return {"lam0": _lam0_bar(v) * lamS, "V_over_Vc": v}
