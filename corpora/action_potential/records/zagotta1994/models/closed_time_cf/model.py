import math


def run(inputs, settings):
    k = inputs["kCfO0"] * math.exp(inputs["zCfO"] * inputs["V"] / inputs["VT"])   # 1/s
    return {"tau": 1e3 / k}   # s -> ms


def symbolic():
    import sympy as sp
    kCfO0, zCfO, VT = sp.symbols("kCfO0 zCfO VT", positive=True)
    V = sp.Symbol("V", real=True)
    return {"tau": 1000 / (kCfO0 * sp.exp(zCfO * V / VT))}
