# Eq. 7 (p. 696); log is decimal, of [Ko] in mM (Eq. 8 and Fig. 9 fix the base).
import math


def run(inputs, settings):
    C = inputs["c1"] - inputs["c2"] * math.log10(inputs["K"])
    return {"alpha": C * math.exp(-(inputs["E"] + inputs["E0"]) / inputs["s"]), "C": C}


def symbolic():
    import sympy as sp
    E = sp.symbols("E", real=True)
    K, c1, c2, E0, s = sp.symbols("K c1 c2 E0 s", positive=True)
    C = c1 - c2 * sp.log(K) / sp.log(10)
    return {"alpha": C * sp.exp(-(E + E0) / s), "C": C}
