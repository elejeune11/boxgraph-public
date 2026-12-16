# Eq. 11 (right-hand form, the one with every symbol defined in the paper): mu Vc depends on
# the sheet and liquid only, so mu V fixes V/Vc. The first form, 3 B kS^3 delta_c/(2 pi mu),
# needs the threshold depth delta_c, given only in the Supplemental Material.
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
    rho, g, h, R = inputs["rho"], inputs["g"], inputs["h"], inputs["R"]
    B, lamS = _lamS(inputs["E"], inputs["nu"], h, rho, g)
    muVc = math.sqrt(3.0) / (2.0 ** (4.0 / 3.0) * math.pi ** (5.0 / 3.0)) * rho * g * h * R * (B / (rho * g * R ** 4)) ** (1.0 / 12.0)
    v = inputs["muV"] / muVc
    return {"lam0": _lam0_bar(v) * lamS, "V_over_Vc": v}
