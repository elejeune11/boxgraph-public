# Eqs. 19-20 as printed: critical wavenumber for uniform growth, expanded in r_m = mu_s/mu_f.
import math


def _cbrt(x):
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def coeffs(nu):
    g1 = 2 ** (2 / 3) * 3 ** (1 / 3) * _cbrt((nu - 1) ** 2 / (3 - 4 * nu))
    g2 = (-507 + 1400 * nu - 1064 * nu**2 - 544 * nu**3 + 960 * nu**4) / (60 * (3 - 4 * nu) ** 2)
    g3 = ((1 - 2 * nu) * (-25 + 80 * nu - 72 * nu**2 - 32 * nu**3 + 64 * nu**4)
          / (2 * 3 ** (2 / 3) * (3 - 4 * nu) ** 2 * _cbrt(8 * nu**2 - 14 * nu + 6)))
    return g1, g2, g3


def run(inputs, settings):
    rm, nu = inputs["rm"], inputs["nu"]
    g1, g2, g3 = coeffs(nu)
    return {"kh": g1 * rm ** (1 / 3) + g2 * rm + g3 * rm ** (4 / 3)}


def symbolic():
    import sympy as sp
    rm, nu = sp.symbols("rm nu", positive=True)
    R = sp.Rational
    g1 = 2 ** R(2, 3) * 3 ** R(1, 3) * ((nu - 1) ** 2 / (3 - 4 * nu)) ** R(1, 3)
    g2 = (-507 + 1400 * nu - 1064 * nu**2 - 544 * nu**3 + 960 * nu**4) / (60 * (3 - 4 * nu) ** 2)
    g3 = ((1 - 2 * nu) * (-25 + 80 * nu - 72 * nu**2 - 32 * nu**3 + 64 * nu**4)
          / (2 * 3 ** R(2, 3) * (3 - 4 * nu) ** 2 * (8 * nu**2 - 14 * nu + 6) ** R(1, 3)))
    return {"kh": g1 * rm ** R(1, 3) + g2 * rm + g3 * rm ** R(4, 3)}
