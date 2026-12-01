# kc = (4/7) pi R E / ((1+nu)(1 - alpha nu)).  nm * kPa = 1e-9 m * 1e3 N/m^2 = 1e-6 N/m = 1e-3 pN/nm.
import math


def run(inputs, settings):
    R, E, nu, alpha = inputs["R"], inputs["E"], inputs["nu"], inputs["alpha"]
    coef = 4.0 / 7.0 / ((1.0 + nu) * (1.0 - alpha * nu))
    return {"kc": coef * math.pi * R * E * 1e-3, "kc_coef": coef}


def symbolic():
    import sympy as sp
    R, E, nu, alpha = sp.symbols("R E nu alpha", positive=True)
    coef = sp.Rational(4, 7) / ((1 + nu) * (1 - alpha * nu))
    return {"kc": coef * sp.pi * R * E * sp.Rational(1, 1000), "kc_coef": coef}
