import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    rt_f_mV = 1000.0 * R * inputs["T"] / F
    return {"dE": rt_f_mV * math.log(inputs["Na_o"] / inputs["Na_o_low"])}


def symbolic():
    import sympy as sp
    Na_o, Na_o_low, T = sp.symbols("Na_o Na_o_low T", positive=True)
    return {"dE": 1000 * sp.Float(R) * T / sp.Float(F) * sp.log(Na_o / Na_o_low)}
