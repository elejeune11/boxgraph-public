import math


def run(inputs, settings):
    nu = inputs["nu"]
    x = inputs["E"] * inputs["t"] / inputs["mu"]
    return {"lam": inputs["h"] * 2.0 * math.pi / (4.0 * (1.0 - nu ** 2)) ** (1.0 / 3.0) * x ** (1.0 / 3.0)}


def symbolic():
    import sympy as sp
    t, E, nu, h, mu = sp.symbols("t E nu h mu", positive=True)
    return {"lam": h * 2 * sp.pi / (4 * (1 - nu ** 2)) ** sp.Rational(1, 3) * (E * t / mu) ** sp.Rational(1, 3)}
