# Eqs. 5 and 6 with (E + Ec), Ec = 80 (added input), in place of the printed (E - 40).
import math


def run(inputs, settings):
    A = inputs["A0"] * math.exp(-inputs["kA"] * inputs["K"])
    u = (inputs["E"] + inputs["Ec"]) / inputs["s"]
    f = 1.0 if u == 0 else u / math.expm1(u)
    return {"alpha": A * inputs["s"] * f}


def symbolic():
    import sympy as sp
    E = sp.symbols("E", real=True)
    K, A0, kA, Ec, s = sp.symbols("K A0 kA Ec s", positive=True)
    return {"alpha": A0 * sp.exp(-kA * K) * (E + Ec) / (sp.exp((E + Ec) / s) - 1)}
