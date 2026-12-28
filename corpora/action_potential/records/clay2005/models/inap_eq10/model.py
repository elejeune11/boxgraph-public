# Eq. 10 (p. 75), the persistent sodium current, uA/cm^2, outward positive:
#   I_NaP = P (V/kTq) (r exp(V/kTq) - s) / {(exp(V/kTq) - 1) (1 + exp(-(V + Vh)/S))}
import math


def value(V, p):
    v = V / p["kTq"]
    f = 1.0 if abs(v) < 1e-9 else v / (math.exp(v) - 1)
    return p["P"] * f * (p["r"] * math.exp(v) - p["s"]) / (1 + math.exp(-(V + p["Vhalf"]) / p["S"]))


def run(inputs, settings):
    I = value(inputs["V"], inputs)
    return {"I": I, "amplitude": -I}


def symbolic():
    import sympy as sp
    V, Vh = sp.symbols("V Vhalf", real=True)
    P, r, s, S, k = sp.symbols("P r s S kTq", positive=True)
    v = V / k
    I = P * v * (r * sp.exp(v) - s) / ((sp.exp(v) - 1) * (1 + sp.exp(-(V + Vh) / S)))
    return {"I": I, "amplitude": -I}
