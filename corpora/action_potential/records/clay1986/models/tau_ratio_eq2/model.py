# Ratio of two values of Eq. 2 (as printed); tau_0 cancels.
import math


def run(inputs, settings):
    b = math.exp(inputs["d"] * inputs["V"] / inputs["kTq"]) / inputs["KD"]
    return {"ratio": (1 + inputs["Ko1"] * b) / (1 + inputs["Ko2"] * b)}


def symbolic():
    import sympy as sp
    Ko1, Ko2, KD, kTq = sp.symbols("Ko1 Ko2 KD kTq", positive=True)
    d, V = sp.symbols("d V", real=True)
    b = sp.exp(d * V / kTq) / KD
    return {"ratio": (1 + Ko1 * b) / (1 + Ko2 * b)}
