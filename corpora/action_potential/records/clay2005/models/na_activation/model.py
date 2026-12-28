# m_oo^3(V) of HH (Fig. 2 legend, p. 63): a_m = -am_A (V + am_V)/(exp(-am_k (V + am_V)) - 1), b_m = bm_A exp(-(V + bm_V)/bm_S).
import math


def value(V, p):
    u = V + p["am_V"]
    a = p["am_A"] / p["am_k"] if abs(u) < 1e-7 else -p["am_A"] * u / (math.exp(-p["am_k"] * u) - 1)
    return (a / (a + p["bm_A"] * math.exp(-(V + p["bm_V"]) / p["bm_S"]))) ** 3


def run(inputs, settings):
    return {"m3": value(inputs["V"], inputs)}


def symbolic():
    import sympy as sp
    V, mV, nV = sp.symbols("V am_V bm_V", real=True)
    A, k, B, S = sp.symbols("am_A am_k bm_A bm_S", positive=True)
    a = -A * (V + mV) / (sp.exp(-k * (V + mV)) - 1)
    return {"m3": (a / (a + B * sp.exp(-(V + nV) / S))) ** 3}
