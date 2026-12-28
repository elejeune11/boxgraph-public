# Eqs. 9 and 10 (pp. 697-698). The numerator 1 of the first term is 1/msec.
import math


def run(inputs, settings):
    E, K = inputs["E"], inputs["K"]
    B = K / (inputs["p"] * K + inputs["q"])
    return {"beta": 1.0 / (math.exp(-(E + inputs["E1"]) / inputs["s1"]) + 1.0) + inputs["c"] * math.exp(-E * B)}


def symbolic():
    import sympy as sp
    E = sp.symbols("E", real=True)
    K, E1, s1, c, p, q = sp.symbols("K E1 s1 c p q", positive=True)
    return {"beta": 1 / (sp.exp(-(E + E1) / s1) + 1) + c * sp.exp(-E * K / (p * K + q))}
