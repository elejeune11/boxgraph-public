import math


def run(inputs, settings):
    return {"k": inputs["k0"] * math.exp(inputs["V"] / inputs["s"])}


def symbolic():
    import sympy as sp
    k0, s = sp.symbols("k0 s", positive=True)
    V = sp.Symbol("V", real=True)
    return {"k": k0 * sp.exp(V / s)}
