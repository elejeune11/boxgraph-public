import math


def run(inputs, settings):
    A, k, t = inputs["A"], inputs["k"], inputs["t"]
    return {"I": A * (math.exp(-k * t) - math.exp(-t))}


def symbolic():
    import sympy as sp
    A, k, t = sp.symbols("A k t", positive=True)
    return {"I": A * (sp.exp(-k * t) - sp.exp(-t))}
