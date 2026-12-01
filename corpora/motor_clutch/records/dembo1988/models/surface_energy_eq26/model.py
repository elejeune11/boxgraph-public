# The numerator of Eq. 26 divided by the density of adhesion molecules.
import math


def run(inputs, settings):
    return {"w": inputs["Bz"] * math.log1p(inputs["Keq"])}


def symbolic():
    import sympy as sp
    Bz, Keq = sp.symbols("Bz Keq", positive=True)
    return {"w": Bz * sp.log(1 + Keq)}
