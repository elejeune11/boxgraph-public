# Area of an annulus: A = pi/4 (Do^2 - Di^2), diameters in nm, area in nm^2.
import math


def run(inputs, settings):
    return {"A": math.pi / 4.0 * (inputs["Do"] ** 2 - inputs["Di"] ** 2)}


def symbolic():
    import sympy as sp
    Do, Di = sp.symbols("Do Di", positive=True)
    return {"A": sp.pi / 4 * (Do ** 2 - Di ** 2)}
