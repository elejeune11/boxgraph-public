# Output in percent.
import math


def run(inputs, settings):
    x = (inputs["V"] - inputs["V_half"]) / inputs["k"]
    return {"r_inf": 100.0 / (1.0 + math.exp(x))}


def symbolic():
    import sympy as sp
    V, V_half, k = sp.symbols("V V_half k", real=True)
    return {"r_inf": 100 / (1 + sp.exp((V - V_half) / k))}
