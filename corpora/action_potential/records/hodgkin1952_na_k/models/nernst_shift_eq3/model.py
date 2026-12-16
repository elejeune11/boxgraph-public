import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    rt_f_mV = 1000.0 * R * inputs["T"] / F
    return {"dE": rt_f_mV * math.log(1.0 / inputs["ratio"])}


def symbolic():
    import sympy as sp
    ratio, T = sp.symbols("ratio T", positive=True)
    return {"dE": 1000 * sp.Float(R) * T / sp.Float(F) * sp.log(1 / ratio)}
