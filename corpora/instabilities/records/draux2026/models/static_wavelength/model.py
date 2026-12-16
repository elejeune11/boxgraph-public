import math


def run(inputs, settings):
    B = inputs["E"] * inputs["h"] ** 3 / (12.0 * (1.0 - inputs["nu"] ** 2))
    return {"lamS": 2.0 * math.pi * (B / (inputs["rho"] * inputs["g"])) ** 0.25}


def symbolic():
    import sympy as sp
    E, nu, h, rho, g = sp.symbols("E nu h rho g", positive=True)
    B = E * h ** 3 / (12 * (1 - nu ** 2))
    return {"lamS": 2 * sp.pi * (B / (rho * g)) ** sp.Rational(1, 4)}
