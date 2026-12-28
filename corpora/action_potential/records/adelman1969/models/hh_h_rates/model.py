# Eqs. 3 and 4 (p. 696), with h_oo and tau_h from Eqs. 1 and 2. E in mV, rates in 1/msec.
# The numerator 1 of Eq. 4 is 1/msec.
import math


def run(inputs, settings):
    E = inputs["E"]
    a = inputs["a0"] * math.exp(-(E + inputs["Ea"]) / inputs["sa"])
    b = 1.0 / (math.exp(-(E + inputs["Eb"]) / inputs["sb"]) + 1.0)
    return {"alpha": a, "beta": b, "h": a / (a + b), "tau": 1.0 / (a + b)}


def symbolic():
    import sympy as sp
    E = sp.symbols("E", real=True)
    a0, Ea, sa, Eb, sb = sp.symbols("a0 Ea sa Eb sb", positive=True)
    a = a0 * sp.exp(-(E + Ea) / sa)
    b = 1 / (sp.exp(-(E + Eb) / sb) + 1)
    return {"alpha": a, "beta": b, "h": a / (a + b), "tau": 1 / (a + b)}
