# Eq. S1: koff,i = k*off exp(Fi/Fb) with Fi = kc xi (pN/nm x nm = pN).
import math


def run(inputs, settings):
    F = inputs["kc"] * inputs["x"]
    return {"koff_i": inputs["koff"] * math.exp(F / inputs["Fb"])}


def symbolic():
    import sympy as sp
    koff, kc, x, Fb = sp.symbols("koff kc x Fb", positive=True)
    return {"koff_i": koff * sp.exp(kc * x / Fb)}
