import math


def run(inputs, settings):
    return {"I": (1.0 - math.exp(-inputs["t"])) ** inputs["x"]}


def symbolic():
    import sympy as sp
    t, x = sp.symbols("t x", positive=True)
    return {"I": (1 - sp.exp(-t)) ** x}
