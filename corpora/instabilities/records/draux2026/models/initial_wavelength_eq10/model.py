import math


def run(inputs, settings):
    return {"lam0_bar": (2.0 * math.pi / 3.0) ** (1.0 / 3.0) * inputs["V_over_Vc"] ** (-1.0 / 3.0)}


def symbolic():
    import sympy as sp
    v = sp.symbols("V_over_Vc", positive=True)
    return {"lam0_bar": (2 * sp.pi / 3) ** sp.Rational(1, 3) * v ** sp.Rational(-1, 3)}
