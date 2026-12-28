# Eq. 8 (p. 71) with p_O taken into the constant gNa. uA/cm^2 to mA/cm^2 is 1e-3; the sign makes inward current positive.
import math


def run(inputs, settings):
    V, E, k = inputs["V"], inputs["ENa"], inputs["kTq"]
    if abs(V) < 1e-7:
        ghk = k * (math.exp(-E / k) - 1.0)
    else:
        ghk = V * (math.exp((V - E) / k) - 1.0) / (math.exp(V / k) - 1.0)
    block = 1.0 + inputs["bCa"] * math.exp(-inputs["dCa"] * V / k)
    return {"Ipeak": -1e-3 * inputs["gNa"] * ghk / block}


def symbolic():
    import sympy as sp
    V, E = sp.symbols("V ENa", real=True)
    g, k, b, d = sp.symbols("gNa kTq bCa dCa", positive=True)
    ghk = V * (sp.exp((V - E) / k) - 1) / (sp.exp(V / k) - 1)
    return {"Ipeak": -g * ghk / (1 + b * sp.exp(-d * V / k)) / 1000}
