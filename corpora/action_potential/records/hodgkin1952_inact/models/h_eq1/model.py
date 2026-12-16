import math


def run(inputs, settings):
    # Eq. 1, V and V_h in mV (the 7 is printed in mV)
    return {"h": 1.0 / (1.0 + math.exp((inputs["Vh"] - inputs["V"]) / 7.0))}


def symbolic():
    import sympy as sp
    Vh, V = sp.symbols("Vh V", real=True)
    return {"h": 1 / (1 + sp.exp((Vh - V) / 7))}
