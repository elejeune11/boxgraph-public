# Eqs. 25, 29, 30 as printed: critical film growth factor for differential growth, expanded in r_m.


def coeffs(nu, rg):
    a = 3 ** (2 / 3) * (1 - nu) ** (4 / 3) / (6 - 8 * nu) ** (2 / 3)
    b = (1 - nu) * (2 * nu - 1) / (4 * nu - 3)
    g4 = ((1 - nu) ** (2 / 3) * (15 * (16 * nu**3 - 8 * nu**2 - 1) * rg
                                 + (4 * nu - 3) * (60 * nu**3 - 101 * nu**2 + 152 * nu - 71))
          / (20 * 2 ** (1 / 3) * 3 ** (2 / 3) * (3 - 4 * nu) ** (7 / 3)))
    g5 = (((16 * nu**4 - 88 * nu**3 + 124 * nu**2 - 79 * nu + 20) * rg
           + 2 * (1 - 2 * nu) * (4 * nu - 3) * (8 * nu**3 - 3 * nu**2 - 2 * nu + 1))
          / (2 ** (5 / 3) * 3 ** (1 / 3) * (1 - nu) ** (-1 / 3) * (3 - 4 * nu) ** (8 / 3)))
    return a, b, g4, g5


def run(inputs, settings):
    rm, nu, rg = inputs["rm"], inputs["nu"], inputs["rg"]
    a, b, g4, g5 = coeffs(nu, rg)
    return {"gf": a * rm ** (2 / 3) + b * rm + g4 * rm ** (4 / 3) + g5 * rm ** (5 / 3)}


def symbolic():
    import sympy as sp
    rm, nu, rg = sp.symbols("rm nu rg", positive=True)
    R = sp.Rational
    a = 3 ** R(2, 3) * (1 - nu) ** R(4, 3) / (6 - 8 * nu) ** R(2, 3)
    b = (1 - nu) * (2 * nu - 1) / (4 * nu - 3)
    g4 = ((1 - nu) ** R(2, 3) * (15 * (16 * nu**3 - 8 * nu**2 - 1) * rg
                                 + (4 * nu - 3) * (60 * nu**3 - 101 * nu**2 + 152 * nu - 71))
          / (20 * 2 ** R(1, 3) * 3 ** R(2, 3) * (3 - 4 * nu) ** R(7, 3)))
    g5 = (((16 * nu**4 - 88 * nu**3 + 124 * nu**2 - 79 * nu + 20) * rg
           + 2 * (1 - 2 * nu) * (4 * nu - 3) * (8 * nu**3 - 3 * nu**2 - 2 * nu + 1))
          / (2 ** R(5, 3) * 3 ** R(1, 3) * (1 - nu) ** R(-1, 3) * (3 - 4 * nu) ** R(8, 3)))
    return {"gf": a * rm ** R(2, 3) + b * rm + g4 * rm ** R(4, 3) + g5 * rm ** R(5, 3)}
