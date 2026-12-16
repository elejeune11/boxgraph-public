# Eq. 10 as printed: N = 8 pi mu / rho, in cgs (poise, g/cm^3 -> cm^2/s).
import math


def run(inputs, settings):
    return {"N": 8.0 * math.pi * inputs["mu"] / inputs["rho"]}


def symbolic():
    import sympy as sp
    mu, rho = sp.symbols("mu rho", positive=True)
    return {"N": 8 * sp.pi * mu / rho}
