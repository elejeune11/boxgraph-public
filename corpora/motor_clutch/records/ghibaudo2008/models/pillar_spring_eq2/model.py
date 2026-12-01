import math

# MPa * um^4 / um^3 = 1 N/m = 1000 nN/um


def run(inputs, settings):
    E, a, b, L, t = inputs["E"], inputs["a"], inputs["b"], inputs["L"], inputs["theta"]
    return {"k": 0.75 * math.pi * E * a * b / L**3 * (a**2 * math.cos(t) ** 2 + b**2 * math.sin(t) ** 2) * 1000.0}


def symbolic():
    import sympy as sp
    E, a, b, L, t = sp.symbols("E a b L theta", positive=True)
    return {"k": sp.Rational(3, 4) * sp.pi * E * a * b / L**3 * (a**2 * sp.cos(t) ** 2 + b**2 * sp.sin(t) ** 2) * 1000}
