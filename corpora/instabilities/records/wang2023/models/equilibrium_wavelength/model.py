import math


def run(inputs, settings):
    B = inputs["h"] ** 3 / (12.0 * (1.0 - inputs["nu"] ** 2))
    return {"lam_eq": 2.0 * math.pi * (B / inputs["K"]) ** 0.25}


def symbolic():
    import sympy as sp
    h, nu, K = sp.symbols("h nu K", positive=True)
    return {"lam_eq": 2 * sp.pi * (h ** 3 / (12 * (1 - nu ** 2)) / K) ** sp.Rational(1, 4)}
