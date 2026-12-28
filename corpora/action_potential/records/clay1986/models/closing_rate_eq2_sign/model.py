# Eq. 2 with the exponent's sign that follows from the printed kappa and l: exp(-qdV/kT).
import math


def run(inputs, settings):
    b = inputs["Ko"] / inputs["KD"] * math.exp(-inputs["d"] * inputs["V"] / inputs["kTq"])
    rate = inputs["rate0"] / (1 + b)
    return {"rate": rate, "tau": 1 / rate}


def symbolic():
    import sympy as sp
    rate0, KD, Ko, kTq = sp.symbols("rate0 KD Ko kTq", positive=True)
    d, V = sp.symbols("d V", real=True)
    rate = rate0 / (1 + Ko / KD * sp.exp(-d * V / kTq))
    return {"rate": rate, "tau": 1 / rate}
