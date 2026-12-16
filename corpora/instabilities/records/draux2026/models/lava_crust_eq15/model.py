# Eq. 15 is solved for h (lambda_S depends on h through B). V/Vc = H^2 sin(theta) lambda_S/(2 L h^2)
# follows from V = H^2 rho g sin(theta)/(2 mu) and Vc = rho g L h^2/(mu lambda_S) (Eq. 9); mu cancels.
import math

from scipy.optimize import brentq


def _lamS(E, nu, h, rho, g):
    B = E * h ** 3 / (12.0 * (1.0 - nu ** 2))
    return 2.0 * math.pi * (B / (rho * g)) ** 0.25


def run(inputs, settings):
    E, nu, rho, g = inputs["E"], inputs["nu"], inputs["rho"], inputs["g"]
    L, H, th, lam0 = inputs["L"], inputs["H"], inputs["theta"], inputs["lam0"]

    def lam0_of(h):
        lS = _lamS(E, nu, h, rho, g)
        return lS * (4.0 * math.pi / (3.0 * math.sin(th))) ** (1.0 / 3.0) * (H ** 2 * lS / (h ** 2 * L)) ** (-1.0 / 3.0)

    # lam0_of grows as h^(7/6): one root
    h = brentq(lambda x: math.log(lam0_of(x) / lam0), 1e-12, 1e3, xtol=1e-18, rtol=1e-14)
    lS = _lamS(E, nu, h, rho, g)
    return {"h": h, "lamS": lS, "V_over_Vc": H ** 2 * math.sin(th) * lS / (2.0 * L * h ** 2)}
