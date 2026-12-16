import math


def run(inputs, settings):
    return {"K": inputs["K0"] * math.exp(inputs["V"] / inputs["s"])}


def symbolic():
    import sympy as sp
    K0, s = sp.symbols("K0 s", positive=True)
    V = sp.Symbol("V", real=True)
    return {"K": K0 * sp.exp(V / s)}
