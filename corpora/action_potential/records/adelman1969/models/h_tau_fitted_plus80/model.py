# h_oo and tau_h from the fitted rates; Eq. 5 with (E + Ec), Ec = 80 (added input).
import math


def run(inputs, settings):
    E, K = inputs["E"], inputs["K"]
    u = (E + inputs["Ec"]) / inputs["s"]
    a = inputs["A0"] * math.exp(-inputs["kA"] * K) * inputs["s"] * (1.0 if u == 0 else u / math.expm1(u))
    B = K / (inputs["p"] * K + inputs["q"])
    b = 1.0 / (math.exp(-(E + inputs["E1"]) / inputs["s1"]) + 1.0) + inputs["c"] * math.exp(-E * B)
    return {"h": a / (a + b), "tau": 1.0 / (a + b)}


def symbolic():
    import sympy as sp
    E = sp.symbols("E", real=True)
    K, A0, kA, Ec, s, E1, s1, c, p, q = sp.symbols("K A0 kA Ec s E1 s1 c p q", positive=True)
    a = A0 * sp.exp(-kA * K) * (E + Ec) / (sp.exp((E + Ec) / s) - 1)
    b = 1 / (sp.exp(-(E + E1) / s1) + 1) + c * sp.exp(-E * K / (p * K + q))
    return {"h": a / (a + b), "tau": 1 / (a + b)}
