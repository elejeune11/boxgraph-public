# Eqs. 26-28 as printed: critical wavenumber for differential growth, expanded in r_m.
import math


def _cbrt(x):
    return math.copysign(abs(x) ** (1.0 / 3.0), x)


def coeffs(nu, rg):
    g1 = 2 ** (2 / 3) * 3 ** (1 / 3) * _cbrt((nu - 1) ** 2 / (3 - 4 * nu))
    g2 = ((15 * (16 * nu**3 - 8 * nu**2 - 1) * rg + 4 * (4 * nu - 3) * (60 * nu**3 - 4 * nu**2 - 62 * nu + 41))
          / (60 * (3 - 4 * nu) ** 2))
    g3 = ((1 - 2 * nu) * ((16 * nu**3 - 8 * nu**2 - 1) * rg + 8 * (8 * nu**4 - 6 * nu**3 - 8 * nu**2 + 10 * nu - 3))
          / (2 * 2 ** (1 / 3) * 3 ** (2 / 3) * (3 - 4 * nu) ** (7 / 3) * _cbrt(1 - nu)))
    return g1, g2, g3


def run(inputs, settings):
    rm, nu, rg = inputs["rm"], inputs["nu"], inputs["rg"]
    g1, g2, g3 = coeffs(nu, rg)
    return {"kh": g1 * rm ** (1 / 3) + g2 * rm + g3 * rm ** (4 / 3)}


def symbolic():
    import sympy as sp
    rm, nu, rg = sp.symbols("rm nu rg", positive=True)
    R = sp.Rational
    g1 = 2 ** R(2, 3) * 3 ** R(1, 3) * ((nu - 1) ** 2 / (3 - 4 * nu)) ** R(1, 3)
    g2 = ((15 * (16 * nu**3 - 8 * nu**2 - 1) * rg + 4 * (4 * nu - 3) * (60 * nu**3 - 4 * nu**2 - 62 * nu + 41))
          / (60 * (3 - 4 * nu) ** 2))
    g3 = ((1 - 2 * nu) * ((16 * nu**3 - 8 * nu**2 - 1) * rg + 8 * (8 * nu**4 - 6 * nu**3 - 8 * nu**2 + 10 * nu - 3))
          / (2 * 2 ** R(1, 3) * 3 ** R(2, 3) * (3 - 4 * nu) ** R(7, 3) * (1 - nu) ** R(1, 3)))
    return {"kh": g1 * rm ** R(1, 3) + g2 * rm + g3 * rm ** R(4, 3)}
