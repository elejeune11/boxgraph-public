import math


def run(inputs, settings):
    return {"l": math.sqrt(inputs["D"] * inputs["tau"])}


def symbolic():
    import sympy as sp
    D, tau = sp.symbols("D tau", positive=True)
    return {"l": sp.sqrt(D * tau)}
