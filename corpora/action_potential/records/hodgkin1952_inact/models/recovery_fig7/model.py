import math


def run(inputs, settings):
    # Fig. 7: y = 1 - A exp(-t/tau), t and tau in ms
    return {"y": 1.0 - inputs["A"] * math.exp(-inputs["t"] / inputs["tau"])}


def symbolic():
    import sympy as sp
    A, tau, t = sp.symbols("A tau t", positive=True)
    return {"y": 1 - A * sp.exp(-t / tau)}
