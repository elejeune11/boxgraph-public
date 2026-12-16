import math


def run(inputs, settings):
    return {"se": inputs["sd"] / math.sqrt(inputs["n"])}


def symbolic():
    import sympy as sp
    sd, n = sp.symbols("sd n", positive=True)
    return {"se": sd / sp.sqrt(n)}
