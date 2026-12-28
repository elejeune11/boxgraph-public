# The GHK relation with the two concentrations written out, as fitted to Fig. 6 (p. 67):
# J = a V' ([K]i exp(V') - [K]o)/(exp(V') - 1), V' = V/kTq. The constant a is not printed; it is an input.
import math


def run(inputs, settings):
    v, Ki, Ko = inputs["V"] / inputs["kTq"], inputs["Ki"], inputs["Ko"]
    if abs(v) < 1e-9:
        return {"I": inputs["a"] * (Ki - Ko)}
    return {"I": inputs["a"] * v * (Ki * math.exp(v) - Ko) / (math.exp(v) - 1)}


def symbolic():
    import sympy as sp
    V = sp.Symbol("V", real=True)
    k, Ki, Ko, a = sp.symbols("kTq Ki Ko a", positive=True)
    v = V / k
    return {"I": a * v * (Ki * sp.exp(v) - Ko) / (sp.exp(v) - 1)}
