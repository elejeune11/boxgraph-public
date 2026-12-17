# Passive totals of a NEURON section with nseg = 1 (our code): area pi diam L (NEURON counts no end caps),
# capacitance cm * area, input resistance of the leak alone 1/(g_pas * area), and the templates' conversion
# factor from a total conductance in nS to a density in S/cm2.
import math


def run(inputs, settings):
    area_um2 = math.pi * inputs["diam"] * inputs["L"]
    area_cm2 = area_um2 * 1e-8
    C_nF = inputs["cm"] * area_cm2 * 1e3  # uF -> nF
    Rin_MOhm = 1.0 / (inputs["g_pas"] * area_cm2) / 1e6
    conv = 1e-9 / area_cm2  # (S/cm2) per nS
    return {"area": area_um2, "C": C_nF, "Rin": Rin_MOhm, "conv": conv}


def symbolic():
    import sympy as sp
    d, L, cm, g = sp.symbols("diam L cm g_pas", positive=True)
    a = sp.pi * d * L
    return {"area": a, "C": cm * a * 1e-8 * 1e3, "Rin": 1 / (g * a * 1e-8) / 1e6, "conv": 1e-9 / (a * 1e-8)}
