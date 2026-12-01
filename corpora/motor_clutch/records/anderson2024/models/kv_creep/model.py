# Kelvin-Voigt element (spring ks parallel to dashpot cs) under a constant load F from t = 0. Units: pN, nm, s.
import math


def run(inputs, settings):
    F, ks, cs, t = (inputs[k] for k in ("F", "ks", "cs", "t"))
    return {"xs": F / ks * (1.0 - math.exp(-ks * t / cs))}


def symbolic():
    import sympy as sp
    F, ks, cs, t = sp.symbols("F ks cs t", positive=True)
    return {"xs": F / ks * (1 - sp.exp(-ks * t / cs))}
