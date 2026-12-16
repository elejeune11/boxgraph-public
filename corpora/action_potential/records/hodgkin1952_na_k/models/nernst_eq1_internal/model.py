import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    rt_f_mV = 1000.0 * R * inputs["T"] / F
    return {"Na_i": inputs["Na_o"] * math.exp(inputs["ENa"] / rt_f_mV)}


def symbolic():
    import sympy as sp
    ENa = sp.Symbol("ENa", real=True)
    Na_o, T = sp.symbols("Na_o T", positive=True)
    return {"Na_i": Na_o * sp.exp(ENa * sp.Float(F) / (1000 * sp.Float(R) * T))}
