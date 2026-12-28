# The number of Na+ channels in the recorded length of axon (p. 82): density times the area of the cylinder.
import math


def run(inputs, settings):
    return {"N": inputs["density"] * math.pi * inputs["diameter"] * inputs["length"]}   # 1/um^2 um um


def symbolic():
    import sympy as sp
    n, d, L = sp.symbols("density diameter length", positive=True)
    return {"N": n * sp.pi * d * L}
