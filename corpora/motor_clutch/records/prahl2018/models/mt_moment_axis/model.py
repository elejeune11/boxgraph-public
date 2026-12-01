# Polar second moment of an annulus about its axis: I_z = pi/32 (Do^4 - Di^4) = pi/2 (Ro^4 - Ri^4).
# Diameters in nm, result in nm^4.
import math


def run(inputs, settings):
    return {"I": math.pi / 32.0 * (inputs["Do"] ** 4 - inputs["Di"] ** 4)}


def symbolic():
    import sympy as sp
    Do, Di = sp.symbols("Do Di", positive=True)
    return {"I": sp.pi / 32 * (Do ** 4 - Di ** 4)}
