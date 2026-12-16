# Eq. 12 at one potential: I'Na/INa = (c e^u - 1)/(e^u - 1), u = (V - VNa) F/RT, c = [Na]'o/[Na]o.
import math

R = 8.314462618  # J/(mol K)
F = 96485.33212  # C/mol


def run(inputs, settings):
    rt_f_mV = 1000.0 * R * inputs["T"] / F
    e = math.exp((inputs["V"] - inputs["VNa"]) / rt_f_mV)
    return {"r": (inputs["ratio"] * e - 1.0) / (e - 1.0)}


def symbolic():
    import sympy as sp
    V, VNa, ratio = sp.symbols("V VNa ratio", real=True)
    T = sp.symbols("T", positive=True)
    e = sp.exp((V - VNa) / (1000 * sp.Float(R) * T / sp.Float(F)))
    return {"r": (ratio * e - 1) / (e - 1)}
