# One exponential from I0 (no prepulse) to Iinf (long prepulse), divided by I0. Times in ms.
import math


def run(inputs, settings):
    I0, Iinf = inputs["I0"], inputs["Iinf"]
    return {"y": (Iinf + (I0 - Iinf) * math.exp(-inputs["t"] / inputs["tau"])) / I0}


def symbolic():
    import sympy as sp
    I0, Iinf, tau, t = sp.symbols("I0 Iinf tau t", positive=True)
    return {"y": (Iinf + (I0 - Iinf) * sp.exp(-t / tau)) / I0}
