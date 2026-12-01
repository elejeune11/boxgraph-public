import math


def run(inputs, settings):
    k = inputs["k0"] * math.exp(inputs["a_kT"] * inputs["f"])
    return {"tau": 1.0 / k}


def symbolic():
    import sympy as sp
    k0, a_kT, f = sp.symbols("k0 a_kT f", positive=True)
    return {"tau": 1 / (k0 * sp.exp(a_kT * f))}
