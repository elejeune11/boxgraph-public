# Printed with "~" and no prefactor; written with a prefactor of 1.
import math


def run(inputs, settings):
    u = inputs["f"] / inputs["fbeta"]
    return {"nu_ratio": u * math.exp(u)}


def symbolic():
    import sympy as sp
    f, fbeta = sp.symbols("f fbeta", positive=True)
    return {"nu_ratio": (f / fbeta) * sp.exp(f / fbeta)}
