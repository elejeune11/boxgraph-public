# Constant-field (GHK) reversal potential shift between two external solutions, internal ions unchanged.
# Permeabilities relative to PNa: PK/PNa = 1/r_NaK, PCs/PNa = r_CsNa. Output in mV, positive toward
# a more negative inside potential (E1 - E2).
import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    rt_f_mV = 1000.0 * R * (inputs["T"] + 273.15) / F
    pk = 1.0 / inputs["r_NaK"]
    num = inputs["Na1"] + pk * inputs["K1"]
    den = inputs["Na2"] + pk * inputs["K2"] + inputs["r_CsNa"] * inputs["Cs2"]
    return {"dE": rt_f_mV * math.log(num / den)}


def symbolic():
    import sympy as sp
    Na1, K1, Na2, K2, Cs2, r_NaK, r_CsNa, T = sp.symbols("Na1 K1 Na2 K2 Cs2 r_NaK r_CsNa T", nonnegative=True)
    rt_f_mV = 1000 * sp.Float(R) * (T + sp.Float(273.15)) / sp.Float(F)
    return {"dE": rt_f_mV * sp.log((Na1 + K1 / r_NaK) / (Na2 + K2 / r_NaK + r_CsNa * Cs2))}
