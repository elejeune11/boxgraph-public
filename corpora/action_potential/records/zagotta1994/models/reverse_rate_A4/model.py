import math


def run(inputs, settings):
    return {"k": inputs["k0"] * math.exp(-inputs["z"] * inputs["V"] / inputs["VT"])}


def symbolic():
    import sympy as sp
    k0, z, VT = sp.symbols("k0 z VT", positive=True)
    V = sp.Symbol("V", real=True)
    return {"k": k0 * sp.exp(-z * V / VT)}
