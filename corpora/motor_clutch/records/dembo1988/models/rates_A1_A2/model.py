# Eqs. A1-A2 (Appendix 1): c.g.s. units throughout (dyn/cm * cm^2 = erg).
import math


def run(inputs, settings):
    x = inputs["Y"] - inputs["lam"]
    k, Bz = inputs["kappa"], inputs["Bz"]
    lin = k * (inputs["lam_ts"] - inputs["lam"]) * x / Bz
    Kf = inputs["Kf0"] * math.exp(-0.5 * k * x * x / Bz) * math.exp(lin)
    Kr = inputs["Kr0"] * math.exp(lin)
    return {"Kf": Kf, "Kr": Kr}


def symbolic():
    import sympy as sp
    Kf0, Kr0, kappa, Y, lam, lam_ts, Bz = sp.symbols("Kf0 Kr0 kappa Y lam lam_ts Bz", positive=True)
    x = Y - lam
    lin = kappa * (lam_ts - lam) * x / Bz
    return {"Kf": Kf0 * sp.exp(-sp.Rational(1, 2) * kappa * x**2 / Bz) * sp.exp(lin),
            "Kr": Kr0 * sp.exp(lin)}
