# Eqs. 18-19: c.g.s. units throughout (dyn/cm * cm^2 = erg).
import math


def run(inputs, settings):
    x2 = (inputs["Y"] - inputs["lam"]) ** 2
    Bz = inputs["Bz"]
    Kf = inputs["Kf0"] * math.exp(-0.5 * inputs["kappa_ts"] * x2 / Bz)
    Kr = inputs["Kr0"] * math.exp(0.5 * (inputs["kappa"] - inputs["kappa_ts"]) * x2 / Bz)
    return {"Kf": Kf, "Kr": Kr}


def symbolic():
    import sympy as sp
    Kf0, Kr0, kappa, kappa_ts, Y, lam, Bz = sp.symbols("Kf0 Kr0 kappa kappa_ts Y lam Bz", positive=True)
    x2 = (Y - lam) ** 2
    return {"Kf": Kf0 * sp.exp(-sp.Rational(1, 2) * kappa_ts * x2 / Bz),
            "Kr": Kr0 * sp.exp(sp.Rational(1, 2) * (kappa - kappa_ts) * x2 / Bz)}
