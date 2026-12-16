import math


def run(inputs, settings):
    return {"CFR_PD": math.sqrt(inputs["Pa_hyp"] - inputs["Pd_hyp"]) / math.sqrt(inputs["Pa_bl"] - inputs["Pd_bl"])}


def symbolic():
    import sympy as sp
    Pah, Pdh, Pab, Pdb = sp.symbols("Pa_hyp Pd_hyp Pa_bl Pd_bl", positive=True)
    return {"CFR_PD": sp.sqrt(Pah - Pdh) / sp.sqrt(Pab - Pdb)}
