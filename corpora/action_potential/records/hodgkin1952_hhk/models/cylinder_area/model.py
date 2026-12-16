import math


def run(inputs, settings):
    return {"A": inputs["L"] * math.pi * inputs["d"]}


def symbolic():
    import sympy as sp
    L, d = sp.symbols("L d", positive=True)
    return {"A": L * sp.pi * d}
