import math


def run(inputs, settings):
    a, b, f = inputs["a"], inputs["b"], inputs["MBF"]
    return {"K1": (1.0 - a * math.exp(-b / f)) * f}


def symbolic():
    import sympy as sp

    a, b, MBF = sp.symbols("a b MBF", positive=True)
    return {"K1": (1 - a * sp.exp(-b / MBF)) * MBF}
