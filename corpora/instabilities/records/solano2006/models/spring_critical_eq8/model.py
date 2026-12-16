# Critical end displacement of the spring-restrained rod (Eq. 8) and the critical load p_c = k_s delta_c.
import math


def run(inputs, settings):
    ks = inputs["ks"]
    pi = math.pi
    w = (8.0 + 108.0 * pi**2 / ks + 12.0 * pi / ks * math.sqrt(12.0 * ks + 81.0 * pi**2)) ** (1.0 / 3.0)
    d = (w - 2.0) ** 2 / (6.0 * w)
    return {"delta_c": d, "p_c": ks * d}


def symbolic():
    import sympy as sp
    ks = sp.symbols("ks", positive=True)
    w = (8 + 108 * sp.pi**2 / ks + 12 * sp.pi / ks * sp.sqrt(12 * ks + 81 * sp.pi**2)) ** sp.Rational(1, 3)
    d = (w - 2) ** 2 / (6 * w)
    return {"delta_c": d, "p_c": ks * d}
