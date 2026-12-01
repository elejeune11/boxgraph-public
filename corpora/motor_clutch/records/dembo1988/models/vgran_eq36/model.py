# Eq. 36, as printed.
import math


def run(inputs, settings):
    p0, p1, p2, V = inputs["p0"], inputs["p1"], inputs["p2"], inputs["Vblood"]
    return {"Vgran": p1 * (1.0 + p0 / V) * (1.0 + p2 * V / p0) * math.log(V / p0)}


def symbolic():
    import sympy as sp
    p0, p1, p2, V = sp.symbols("p0 p1 p2 Vblood", positive=True)
    return {"Vgran": p1 * (1 + p0 / V) * (1 + p2 * V / p0) * sp.log(V / p0)}
