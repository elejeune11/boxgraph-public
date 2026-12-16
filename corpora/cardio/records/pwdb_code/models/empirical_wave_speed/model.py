# Port of empirical_wave_speed (lines 1939-1945): rho in kg/m^3 is divided by 1000 to g/cm^3, the result in cm/s by 100 to m/s.
import math


def run(inputs, settings):
    r, k1, k2, k3, rho = (inputs[k] for k in ("ave_radius_cm", "k1", "k2", "k3", "rho"))
    eh_d0 = k1 * math.exp(k2 * r) + k3
    c0_sq = (2.0 / 3.0) * (eh_d0 / (rho / 1000.0))
    return {"wave_speed": math.sqrt(c0_sq) / 100.0}


def symbolic():
    import sympy as sp
    r, k1, k3, rho = sp.symbols("ave_radius_cm k1 k3 rho", positive=True)
    k2 = sp.Symbol("k2", real=True)
    return {"wave_speed": sp.sqrt(sp.Rational(2, 3) * (k1 * sp.exp(k2 * r) + k3) / (rho / 1000)) / 100}
