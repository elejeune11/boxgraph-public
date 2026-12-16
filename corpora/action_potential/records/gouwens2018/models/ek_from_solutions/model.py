import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    k_i = inputs["K_gluc_i"] + inputs["KCl_i"] + inputs["K_tit_i"]
    return {"EK": 1000.0 * R * inputs["T"] / F * math.log(inputs["K_o"] / k_i)}


def symbolic():
    import sympy as sp
    K_o, K_gluc_i, KCl_i, K_tit_i, T = sp.symbols("K_o K_gluc_i KCl_i K_tit_i T", positive=True)
    return {"EK": 1000 * sp.Float(R) * T / sp.Float(F) * sp.log(K_o / (K_gluc_i + KCl_i + K_tit_i))}
