"""Period of a sine wave sin(omega t): 2 pi / omega (the periods quoted for Eq. 1)."""
import math


def run(inputs, settings):
    return {"period": 2.0 * math.pi / inputs["omega"]}


def symbolic():
    import sympy as sp
    w = sp.symbols("omega", positive=True)
    return {"period": 2 * sp.pi / w}
