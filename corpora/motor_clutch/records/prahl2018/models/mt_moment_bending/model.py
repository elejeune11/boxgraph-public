# Bending second moment of an annulus about a diameter: I = pi/64 (Do^4 - Di^4). nm in, nm^4 out.
import math


def run(inputs, settings):
    return {"I": math.pi / 64.0 * (inputs["Do"] ** 4 - inputs["Di"] ** 4)}


def symbolic():
    import sympy as sp
    Do, Di = sp.symbols("Do Di", positive=True)
    return {"I": sp.pi / 64 * (Do ** 4 - Di ** 4)}
