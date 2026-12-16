import math


def run(inputs, settings):
    delta = inputs["delta0"] * math.exp(-inputs["zd"] * inputs["V"] / inputs["VT"])
    return {"kc": inputs["N"] * delta / inputs["theta"]}


def symbolic():
    import sympy as sp
    delta0, zd, theta, N, VT = sp.symbols("delta0 zd theta N VT", positive=True)
    V = sp.Symbol("V", real=True)
    return {"kc": N * delta0 * sp.exp(-zd * V / VT) / theta}
