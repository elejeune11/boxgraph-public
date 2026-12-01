# Eq. 2: bac = Nac kbar x/(x + 3 kbar) * ka/(k0d (k0d + ka)), x = 2 pi R E; R [nm] * E [kPa] = 1e-3 pN/nm.
import math


def run(inputs, settings):
    Nac, kbar, R, E, ka, k0d = (inputs[k] for k in ("Nac", "kbar", "R", "E", "ka", "k0d"))
    x = 2.0 * math.pi * R * E * 1e-3
    return {"bac": Nac * kbar * x / (x + 3.0 * kbar) * ka / (k0d * (k0d + ka))}


def symbolic():
    import sympy as sp
    Nac, kbar, R, E, ka, k0d = sp.symbols("Nac kbar R E ka k0d", positive=True)
    x = 2 * sp.pi * R * E * sp.Rational(1, 1000)
    return {"bac": Nac * kbar * x / (x + 3 * kbar) * ka / (k0d * (k0d + ka))}
