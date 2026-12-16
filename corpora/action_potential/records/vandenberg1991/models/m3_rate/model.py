# k = A exp(q V / (RT/F)); A in 1/s, V and RT/F in mV, q signed as printed.
import math


def run(inputs, settings):
    return {"k": inputs["A"] * math.exp(inputs["q"] * inputs["V"] / inputs["RT_F"])}


def symbolic():
    import sympy as sp
    A, q, RT_F, V = sp.symbols("A q RT_F V")
    return {"k": A * sp.exp(q * V / RT_F)}
