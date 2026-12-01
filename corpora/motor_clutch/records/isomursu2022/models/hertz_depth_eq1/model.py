# Eq. 1: delta = R - sqrt(R^2 - r^2).
import math


def run(inputs, settings):
    R, r = inputs["R"], inputs["r"]
    return {"delta": R - math.sqrt(R * R - r * r)}


def symbolic():
    import sympy as sp
    R, r = sp.symbols("R r", positive=True)
    return {"delta": R - sp.sqrt(R**2 - r**2)}
