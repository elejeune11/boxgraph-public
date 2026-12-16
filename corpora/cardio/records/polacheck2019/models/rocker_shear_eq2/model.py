"""Eq. 2: tau0 = (r/2) rho g sin(alpha), in CGS (dyne/cm^2)."""
import math


def run(inputs, settings):
    r_cm = inputs["r"] * 1e-4  # um -> cm
    alpha = math.radians(inputs["alpha"])
    return {"tau0": 0.5 * r_cm * inputs["rho"] * inputs["g"] * math.sin(alpha)}


def symbolic():
    import sympy as sp
    r, rho, g, alpha = sp.symbols("r rho g alpha", positive=True)
    return {"tau0": r / 10**4 / 2 * rho * g * sp.sin(alpha * sp.pi / 180)}
