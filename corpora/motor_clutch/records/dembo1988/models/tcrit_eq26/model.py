# Eq. 26: erg * cm^-2 = dyn/cm.
import math


def run(inputs, settings):
    num = inputs["Bz"] * inputs["Atotal"] * math.log1p(inputs["Keq"])
    return {"Tcrit": num / (1.0 + math.cos(inputs["theta"]))}


def symbolic():
    import sympy as sp
    Bz, Atotal, Keq, theta = sp.symbols("Bz Atotal Keq theta", positive=True)
    return {"Tcrit": Bz * Atotal * sp.log(1 + Keq) / (1 + sp.cos(theta))}
