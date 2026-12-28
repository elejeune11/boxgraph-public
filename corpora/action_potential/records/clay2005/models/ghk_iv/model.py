# The GHK current-voltage relation of the Fig. 1 legend (p. 62): a V (exp((V - E_K)/kTq) - 1)/(exp(V/kTq) - 1).
# The constant a is not printed: prefactor unknown, a = 1 here.
import math


def run(inputs, settings):
    V, EK, k = inputs["V"], inputs["EK"], inputs["kTq"]
    if abs(V) < 1e-9:
        return {"I": k * (math.exp(-EK / k) - 1)}
    return {"I": V * (math.exp((V - EK) / k) - 1) / (math.exp(V / k) - 1)}


def symbolic():
    import sympy as sp
    V, EK = sp.symbols("V EK", real=True)
    k = sp.Symbol("kTq", positive=True)
    return {"I": V * (sp.exp((V - EK) / k) - 1) / (sp.exp(V / k) - 1)}
