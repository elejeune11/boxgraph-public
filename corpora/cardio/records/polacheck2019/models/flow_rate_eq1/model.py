"""Eq. 1: Q = pi r^3 tau0 / (4 mu), computed in CGS and returned in uL/min."""
import math


def run(inputs, settings):
    r_cm = inputs["r"] * 1e-4          # um -> cm
    mu_P = inputs["mu"] * 1e-2         # cP -> poise (dyne s/cm^2)
    q_cm3_s = math.pi * r_cm**3 * inputs["tau0"] / (4.0 * mu_P)
    return {"Q": q_cm3_s * 1e3 * 60.0}  # cm^3/s -> uL/min


def symbolic():
    import sympy as sp
    r, mu, tau0 = sp.symbols("r mu tau0", positive=True)
    return {"Q": sp.pi * (r * sp.Rational(1, 10**4))**3 * tau0 / (4 * mu / 100) * 1000 * 60}
