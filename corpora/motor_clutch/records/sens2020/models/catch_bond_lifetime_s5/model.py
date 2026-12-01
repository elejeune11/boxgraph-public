import math


def run(inputs, settings):
    x = abs(inputs["fb"]) / inputs["fbstar"]
    b = inputs["betac"]
    koff = inputs["koff0"] * math.exp(x) * (1 + b * math.exp(-2 * x)) / (1 + b)   # SI Eq. S5
    return {"tau": 1.0 / koff}


def symbolic():
    import sympy as sp
    fb, fbstar, koff0, betac = sp.symbols("fb fbstar koff0 betac", positive=True)
    x = fb / fbstar
    return {"tau": (1 + betac) / (koff0 * sp.exp(x) * (1 + betac * sp.exp(-2 * x)))}
