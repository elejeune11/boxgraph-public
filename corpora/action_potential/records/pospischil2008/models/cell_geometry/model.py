# Passive totals of a cylinder of diameter d and length L (Sect. 2.1).
# Area A = pi d L (lateral surface; the paper does not say whether the end caps count).
# Units: L, d in um; Cm in uF/cm^2; gleak in S/cm^2 -> C in nF, Gleak in nS, Rin in megaohm.
import math


def run(inputs, settings):
    area_cm2 = math.pi * (inputs["d"] * 1e-4) * (inputs["L"] * 1e-4)
    C_nF = inputs["Cm"] * area_cm2 * 1e3          # uF -> nF
    G_S = inputs["gleak"] * area_cm2
    return {"C": C_nF, "Gleak": G_S * 1e9, "Rin": 1.0 / G_S / 1e6}


def symbolic():
    import sympy as sp
    L, d, Cm, gleak = sp.symbols("L d Cm gleak", positive=True)
    A = sp.pi * d * 1e-4 * L * 1e-4
    return {"C": Cm * A * 1e3, "Gleak": gleak * A * 1e9, "Rin": 1 / (gleak * A) / 1e6}
