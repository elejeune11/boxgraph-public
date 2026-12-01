import math


def run(inputs, settings):
    return {"ell": math.sqrt(inputs["kT"] / inputs["ks"])}


def symbolic():
    import sympy as sp
    kT, ks = sp.symbols("kT ks", positive=True)
    return {"ell": sp.sqrt(kT / ks)}
