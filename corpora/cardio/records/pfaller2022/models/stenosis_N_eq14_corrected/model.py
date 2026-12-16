# Eq. 14 with the two corrections of model.yaml: leading sign +, expansion term squared.
# Re and S0 as in stenosis_N_eq14.
import math


def run(inputs, settings):
    rho, mu, Kt = inputs["rho"], inputs["mu"], inputs["Kt"]
    D0, r, L, Q0, Q1 = inputs["D0"], inputs["r"], inputs["L"], inputs["Q0"], inputs["Q1"]
    S0 = math.pi * D0 ** 2 / 4.0
    Ss = S0 / r
    Re = rho * (Q0 / S0) * D0 / mu
    Kv = 32.0 * (L / D0) * r ** 2
    N = (Ss ** 2) * Q0 ** 2 * (Kv / Re + Kt / 2.0 * (r - 1.0) ** 2) / (S0 ** 2 * Q1 * L)
    return {"N": N}


def symbolic():
    import sympy as sp
    rho, mu, Kt, D0, r, L, Q0, Q1 = sp.symbols("rho mu Kt D0 r L Q0 Q1", positive=True)
    S0 = sp.pi * D0 ** 2 / 4
    Ss = S0 / r
    Re = rho * (Q0 / S0) * D0 / mu
    Kv = 32 * (L / D0) * r ** 2
    return {"N": (Ss ** 2) * Q0 ** 2 * (Kv / Re + Kt / 2 * (r - 1) ** 2) / (S0 ** 2 * Q1 * L)}
