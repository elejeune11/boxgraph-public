import math


def run(inputs, settings):
    k = inputs["inv_toff"] * math.exp(inputs["f"] / inputs["fbeta"])
    return {"k": k, "tau": 1.0 / k}


def symbolic():
    import sympy as sp
    inv_toff, fbeta, f = sp.symbols("inv_toff fbeta f", positive=True)
    k = inv_toff * sp.exp(f / fbeta)
    return {"k": k, "tau": 1 / k}
