# Eq. S5: kappa = 2 kbar pi R E / (2 pi R E + 3 kbar).  R [nm] * E [kPa] = 1e-3 pN/nm.
import math


def run(inputs, settings):
    kbar = inputs["kbar"]
    x = 2.0 * math.pi * inputs["R"] * inputs["E"] * 1e-3
    return {"kappa": kbar * x / (x + 3.0 * kbar)}


def symbolic():
    import sympy as sp
    kbar, R, E = sp.symbols("kbar R E", positive=True)
    x = 2 * sp.pi * R * E * sp.Rational(1, 1000)
    return {"kappa": kbar * x / (x + 3 * kbar)}
