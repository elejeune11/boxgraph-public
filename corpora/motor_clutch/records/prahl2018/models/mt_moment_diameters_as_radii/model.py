# I = pi/2 (Do^4 - Di^4): the radius form of the polar moment with diameters in it. nm in, nm^4 out.
import math


def run(inputs, settings):
    return {"I": math.pi / 2.0 * (inputs["Do"] ** 4 - inputs["Di"] ** 4)}


def symbolic():
    import sympy as sp
    Do, Di = sp.symbols("Do Di", positive=True)
    return {"I": sp.pi / 2 * (Do ** 4 - Di ** 4)}
