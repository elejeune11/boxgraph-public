# Round lumen: A = (pi/4) D^2, D in mm, A in mm^2.
import math


def run(inputs, settings):
    return {"A": math.pi / 4 * inputs["D"] ** 2}


def symbolic():
    import sympy as sp
    D = sp.symbols("D", positive=True)
    return {"A": sp.pi / 4 * D**2}
