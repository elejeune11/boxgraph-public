import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    na_o = inputs["NaCl_o"] + inputs["NaHCO3_o"] + inputs["NaH2PO4_o"]
    return {"ENa": 1000.0 * R * inputs["T"] / F * math.log(na_o / inputs["Na_i"])}


def symbolic():
    import sympy as sp
    NaCl_o, NaHCO3_o, NaH2PO4_o, Na_i, T = sp.symbols("NaCl_o NaHCO3_o NaH2PO4_o Na_i T", positive=True)
    return {"ENa": 1000 * sp.Float(R) * T / sp.Float(F) * sp.log((NaCl_o + NaHCO3_o + NaH2PO4_o) / Na_i)}
