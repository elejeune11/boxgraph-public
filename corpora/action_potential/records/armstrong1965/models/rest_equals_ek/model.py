import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    rt_f_mV = 1000.0 * R * inputs["T"] / F
    return {"RP": rt_f_mV * math.log(inputs["K_o"] / inputs["K_i"])}


def symbolic():
    import sympy as sp
    K_o, K_i, T = sp.symbols("K_o K_i T", positive=True)
    return {"RP": 1000 * sp.Float(R) * T / sp.Float(F) * sp.log(K_o / K_i)}
