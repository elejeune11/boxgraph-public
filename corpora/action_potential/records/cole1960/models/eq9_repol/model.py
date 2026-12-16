import math


def run(inputs, settings):
    return {"I": math.exp(-inputs["x"] * inputs["t"])}


def symbolic():
    import sympy as sp
    t, x = sp.symbols("t x", positive=True)
    return {"I": sp.exp(-x * t)}
