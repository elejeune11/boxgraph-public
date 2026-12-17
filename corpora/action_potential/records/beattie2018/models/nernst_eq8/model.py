"""Eq. 8: the Nernst potential E_K = (RT/zF) ln([K]out/[K]in). R and F are the CODATA values."""
import math

R = 8.314462618       # J/(mol K)
F = 96485.33212       # C/mol


def run(inputs, settings):
    T = inputs["T"]
    ek_volt = R * T / (inputs["z"] * F) * math.log(inputs["K_out"] / inputs["K_in"])
    return {"E_K": ek_volt * 1000.0}


def symbolic():
    import sympy as sp
    T, z, ko, ki = sp.symbols("T z K_out K_in", positive=True)
    return {"E_K": 1000 * R * T / (z * F) * sp.log(ko / ki)}
