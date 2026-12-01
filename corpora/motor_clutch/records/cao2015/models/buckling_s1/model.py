# Eq. S1 with I = pi r^4 / 4: the paper gives the fibre radius r and calls I the area moment
# of inertia; a solid circular section is the reading used here.
# E in MPa -> Pa (1e6), r in nm -> m (1e-9), l in um -> m (1e-6); N -> pN (1e12).
import math


def run(inputs, settings):
    E = inputs["E"] * 1e6
    r = inputs["r"] * 1e-9
    l = inputs["l"] * 1e-6
    I = math.pi * r**4 / 4.0
    return {"Fcr": math.pi**2 * E * I / (inputs["K"] * l) ** 2 * 1e12}


def symbolic():
    import sympy as sp
    E, r, l, K = sp.symbols("E r l K", positive=True)
    I = sp.pi * (r * sp.Rational(1, 10**9)) ** 4 / 4
    return {"Fcr": sp.pi**2 * (E * 10**6) * I / (K * l * sp.Rational(1, 10**6)) ** 2 * 10**12}
