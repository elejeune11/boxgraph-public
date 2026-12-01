# Eq. 19 rewritten with (29c) and (30c): (kappa - kappa_ts)(Y - lambda)^2/B_z = F_kappa * Yhat^2.
import math


def run(inputs, settings):
    return {"tau": inputs["tau0"] * math.exp(-0.5 * inputs["Fk"] * inputs["Yhat"] ** 2)}


def symbolic():
    import sympy as sp
    tau0, Yhat = sp.symbols("tau0 Yhat", positive=True)
    Fk = sp.Symbol("Fk", real=True)
    return {"tau": tau0 * sp.exp(-sp.Rational(1, 2) * Fk * Yhat**2)}
