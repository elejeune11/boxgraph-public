import math


def run(inputs, settings):
    fp = inputs["F"] * (1.0 - inputs["Hct"])
    return {"E": 1.0 - math.exp(-inputs["PS"] / fp)}


def symbolic():
    import sympy as sp
    PS, F = sp.symbols("PS F", positive=True)
    Hct = sp.symbols("Hct", nonnegative=True)
    return {"E": 1 - sp.exp(-PS / (F * (1 - Hct)))}
