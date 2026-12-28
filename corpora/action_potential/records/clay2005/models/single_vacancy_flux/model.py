# Eq. 7 (p. 67), the single-vacancy model of single-file permeation, V' = V/kTq:
#   J = a exp(-(2 d1 + d2) V') ([K]i exp(V') - [K]o) / (cosh(d1 V') exp(3 d2 V') + 2 cosh(d2 V'))
# The doubled solidus of the print is read as one division. The constant a is not printed; it is an input.
import math


def run(inputs, settings):
    v, d1, d2 = inputs["V"] / inputs["kTq"], inputs["d1"], inputs["d2"]
    num = inputs["a"] * math.exp(-(2 * d1 + d2) * v) * (inputs["Ki"] * math.exp(v) - inputs["Ko"])
    return {"I": num / (math.cosh(d1 * v) * math.exp(3 * d2 * v) + 2 * math.cosh(d2 * v))}


def symbolic():
    import sympy as sp
    V = sp.Symbol("V", real=True)
    k, Ki, Ko, d1, d2, a = sp.symbols("kTq Ki Ko d1 d2 a", positive=True)
    v = V / k
    return {"I": a * sp.exp(-(2 * d1 + d2) * v) * (Ki * sp.exp(v) - Ko) / (sp.cosh(d1 * v) * sp.exp(3 * d2 * v) + 2 * sp.cosh(d2 * v))}
