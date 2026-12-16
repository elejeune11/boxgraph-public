# Intuitive method for a pinned-pinned column (Eqs. 5, 7-11).
# Lengths are scaled by L (xi = x/L) and deflections by r. Eq. 5 then gives
# lambda_Ta = (a/r)^2 * (1/2) * int_0^1 (dphi/dxi)^2 dxi, with phi the shape at unit central deflection.
import math

from scipy.integrate import quad


def run(inputs, settings):
    lam_L = math.pi ** 2                                         # Eq. 9
    dphi = lambda xi: math.pi * math.cos(math.pi * xi)           # phi = sin(pi xi), Eq. 8
    c_Ta = 0.5 * quad(lambda xi: dphi(xi) ** 2, 0.0, 1.0, epsabs=1e-14, epsrel=1e-13)[0]  # Eq. 5 at a/r = 1
    return {"lambda_L": lam_L, "gamma": c_Ta / lam_L}            # Eq. 7 -> Eq. 21


def symbolic():
    import sympy as sp
    xi = sp.symbols("xi")
    phi = sp.sin(sp.pi * xi)
    c_Ta = sp.Rational(1, 2) * sp.integrate(sp.diff(phi, xi) ** 2, (xi, 0, 1))
    return {"lambda_L": sp.pi ** 2, "gamma": sp.simplify(c_Ta / sp.pi ** 2)}
