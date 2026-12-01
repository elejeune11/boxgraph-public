# Eq. S1: koff(i,j) = k*off exp(Fclutch(i,j)/Fbond). Units: 1/s, pN.
import math


def run(inputs, settings):
    return {"koff_ij": inputs["koff"] * math.exp(inputs["Fc"] / inputs["Fb"])}


def symbolic():
    import sympy as sp
    koff, Fc, Fb = sp.symbols("koff Fc Fb", positive=True)
    return {"koff_ij": koff * sp.exp(Fc / Fb)}
