# g_leak (S/cm^2) = G_leak (nS) / (pi d L), with d, L in um.
import math


def run(inputs, settings):
    area_cm2 = math.pi * (inputs["d"] * 1e-4) * (inputs["L"] * 1e-4)
    return {"gleak": inputs["Gleak"] * 1e-9 / area_cm2}


def symbolic():
    import sympy as sp
    Gleak, L, d = sp.symbols("Gleak L d", positive=True)
    return {"gleak": Gleak * 1e-9 / (sp.pi * d * 1e-4 * L * 1e-4)}
