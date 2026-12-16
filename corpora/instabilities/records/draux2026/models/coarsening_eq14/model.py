import math


def run(inputs, settings):
    nu = inputs["nu"]
    return {"lam_over_h": 2.0 * math.pi / (4.0 * (1.0 - nu ** 2)) ** (1.0 / 3.0) * inputs["Et_over_mu"] ** (1.0 / 3.0)}


def symbolic():
    import sympy as sp
    x, nu = sp.symbols("Et_over_mu nu", positive=True)
    return {"lam_over_h": 2 * sp.pi / (4 * (1 - nu ** 2)) ** sp.Rational(1, 3) * x ** sp.Rational(1, 3)}
