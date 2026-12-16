import math


def run(inputs, settings):
    x = math.exp(-inputs["z"] * inputs["V"] / inputs["VT"]) / inputs["K0"]
    return {"Po": (1.0 / (1.0 + x)) ** inputs["n"]}


def symbolic():
    import sympy as sp
    n, K0, z, VT = sp.symbols("n K0 z VT", positive=True)
    V = sp.Symbol("V", real=True)
    return {"Po": (1 / (1 + sp.exp(-z * V / VT) / K0)) ** n}
