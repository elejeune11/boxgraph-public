# Eqs. 3 and 4 (p. 696) through tau_h = 1/(alpha_h + beta_h); the unknown factor is 1 here and fitted by the build.
import math


def run(inputs, settings):
    E = inputs["E"]
    a = inputs["a0"] * math.exp(-(E + inputs["Ea"]) / inputs["sa"])
    b = 1.0 / (math.exp(-(E + inputs["Eb"]) / inputs["sb"]) + 1.0)
    return {"tau": 1.0 / (a + b)}


def symbolic():
    import sympy as sp
    E = sp.symbols("E", real=True)
    a0, Ea, sa, Eb, sb = sp.symbols("a0 Ea sa Eb sb", positive=True)
    return {"tau": 1 / (a0 * sp.exp(-(E + Ea) / sa) + 1 / (sp.exp(-(E + Eb) / sb) + 1))}
