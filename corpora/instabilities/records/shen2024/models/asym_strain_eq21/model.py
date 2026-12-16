# Eqs. 21-22 as printed: critical nominal strain for uniform growth, expanded in r_m = mu_s/mu_f.


def coeffs(nu):
    a = 3 ** (2 / 3) * (1 - nu) ** (4 / 3) / (6 - 8 * nu) ** (2 / 3)
    b = (1 - nu) * (2 * nu - 1) / (4 * nu - 3)
    g4 = ((1 - nu) ** (2 / 3) * (240 * nu**4 + 16 * nu**3 - 199 * nu**2 + 160 * nu - 72)
          / (20 * 2 ** (1 / 3) * 3 ** (2 / 3) * (3 - 4 * nu) ** (7 / 3)))
    g5 = ((128 * nu**6 - 256 * nu**5 - 20 * nu**4 + 434 * nu**3 - 431 * nu**2 + 167 * nu - 22)
          / (2 * 2 ** (2 / 3) * 3 ** (1 / 3) * (3 - 4 * nu) ** (8 / 3) * (1 - nu) ** (2 / 3)))
    return a, b, g4, g5


def run(inputs, settings):
    rm, nu = inputs["rm"], inputs["nu"]
    a, b, g4, g5 = coeffs(nu)
    return {"eps": a * rm ** (2 / 3) + b * rm + g4 * rm ** (4 / 3) + g5 * rm ** (5 / 3)}


def symbolic():
    import sympy as sp
    rm, nu = sp.symbols("rm nu", positive=True)
    R = sp.Rational
    a = 3 ** R(2, 3) * (1 - nu) ** R(4, 3) / (6 - 8 * nu) ** R(2, 3)
    b = (1 - nu) * (2 * nu - 1) / (4 * nu - 3)
    g4 = ((1 - nu) ** R(2, 3) * (240 * nu**4 + 16 * nu**3 - 199 * nu**2 + 160 * nu - 72)
          / (20 * 2 ** R(1, 3) * 3 ** R(2, 3) * (3 - 4 * nu) ** R(7, 3)))
    g5 = ((128 * nu**6 - 256 * nu**5 - 20 * nu**4 + 434 * nu**3 - 431 * nu**2 + 167 * nu - 22)
          / (2 * 2 ** R(2, 3) * 3 ** R(1, 3) * (3 - 4 * nu) ** R(8, 3) * (1 - nu) ** R(2, 3)))
    return {"eps": a * rm ** R(2, 3) + b * rm + g4 * rm ** R(4, 3) + g5 * rm ** R(5, 3)}
