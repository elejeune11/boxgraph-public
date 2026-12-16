import math


def run(inputs, settings):
    # Eq. 1 moved along V by dV (mV): exp((Vh - V - dV)/7) = (1/h0 - 1) exp(-dV/7)
    h0 = inputs["h0"]
    return {"h1": 1.0 / (1.0 + (1.0 / h0 - 1.0) * math.exp(-inputs["dV"] / 7.0))}


def symbolic():
    import sympy as sp
    h0, dV = sp.symbols("h0 dV", real=True)
    return {"h1": 1 / (1 + (1 / h0 - 1) * sp.exp(-dV / 7))}
