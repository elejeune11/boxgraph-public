import math

# MPa * um^4 / um^3 = MPa * um = 1 N/m = 1000 nN/um


def run(inputs, settings):
    E, r, L = inputs["E"], inputs["r"], inputs["L"]
    return {"k": 0.75 * math.pi * E * r**4 / L**3 * 1000.0}


def symbolic():
    import sympy as sp
    E, r, L = sp.symbols("E r L", positive=True)
    return {"k": sp.Rational(3, 4) * sp.pi * E * r**4 / L**3 * 1000}
