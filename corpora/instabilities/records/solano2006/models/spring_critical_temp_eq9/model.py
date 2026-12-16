# Critical temperature of the spring-restrained rod: Delta t_c = delta_c (k_s + lambda^2) (Eq. 9),
# with delta_c from Eq. 8.
import math


def run(inputs, settings):
    ks, lam = inputs["ks"], inputs["lam"]
    pi = math.pi
    w = (8.0 + 108.0 * pi**2 / ks + 12.0 * pi / ks * math.sqrt(12.0 * ks + 81.0 * pi**2)) ** (1.0 / 3.0)
    d = (w - 2.0) ** 2 / (6.0 * w)
    return {"dt_c": d * (ks + lam**2)}


def symbolic():
    import sympy as sp
    ks, lam = sp.symbols("ks lam", positive=True)
    w = (8 + 108 * sp.pi**2 / ks + 12 * sp.pi / ks * sp.sqrt(12 * ks + 81 * sp.pi**2)) ** sp.Rational(1, 3)
    d = (w - 2) ** 2 / (6 * w)
    return {"dt_c": d * (ks + lam**2)}
