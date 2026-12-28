# Eq. 8 (p. 696).
import math


def run(inputs, settings):
    return {"alpha": inputs["C"] * math.exp(-(inputs["E"] + inputs["E0"]) / inputs["s"])}


def symbolic():
    import sympy as sp
    E = sp.symbols("E", real=True)
    C, E0, s = sp.symbols("C E0 s", positive=True)
    return {"alpha": C * sp.exp(-(E + E0) / s)}
