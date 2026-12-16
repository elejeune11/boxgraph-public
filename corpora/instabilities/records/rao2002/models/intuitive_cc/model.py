# Intuitive method for a clamped-clamped column (Eqs. 5, 7, 12-15), xi = x/L, deflection in units of r.
import math

from scipy.integrate import quad


def run(inputs, settings):
    lam_L = 4 * math.pi ** 2                                              # Eq. 13
    dphi = lambda xi: 0.5 * 2 * math.pi * math.sin(2 * math.pi * xi)      # phi = (1/2)[1 - cos(2 pi xi)], Eq. 12
    c_Ta = 0.5 * quad(lambda xi: dphi(xi) ** 2, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)[0]  # Eq. 5 at a/r = 1
    return {"lambda_L": lam_L, "gamma": c_Ta / lam_L}                     # Eq. 7 -> Eq. 21


def symbolic():
    import sympy as sp
    xi = sp.symbols("xi")
    phi = (1 - sp.cos(2 * sp.pi * xi)) / 2
    c_Ta = sp.Rational(1, 2) * sp.integrate(sp.diff(phi, xi) ** 2, (xi, 0, 1))
    return {"lambda_L": 4 * sp.pi ** 2, "gamma": sp.simplify(c_Ta / (4 * sp.pi ** 2))}
