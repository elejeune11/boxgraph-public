import math


def run(inputs, settings):
    return {"bound": math.log(inputs["N"])}


def symbolic():
    import sympy as sp
    N = sp.symbols("N", positive=True)
    return {"bound": sp.log(N)}
