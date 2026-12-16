# As stenosis_dp_1d, with N from Eq. 14 corrected (leading +, expansion term squared). cgs.
import math


def run(inputs, settings):
    rho, mu, Kt = inputs["rho"], inputs["mu"], inputs["Kt"]
    D0, r, L, Q = inputs["D0"], inputs["r"], inputs["L"], inputs["Q"]
    S0 = math.pi * D0 ** 2 / 4.0
    Ss = S0 / r
    Re = rho * (Q / S0) * D0 / mu
    Kv = 32.0 * (L / D0) * r ** 2
    N = (Ss ** 2) * Q ** 2 * (Kv / Re + Kt / 2.0 * (r - 1.0) ** 2) / (S0 ** 2 * Q * L)
    return {"dp": rho * N * Q * L / Ss ** 2}


def symbolic():
    import sympy as sp
    rho, mu, Kt, D0, r, L, Q = sp.symbols("rho mu Kt D0 r L Q", positive=True)
    S0 = sp.pi * D0 ** 2 / 4
    Ss = S0 / r
    Re = rho * (Q / S0) * D0 / mu
    Kv = 32 * (L / D0) * r ** 2
    N = (Ss ** 2) * Q ** 2 * (Kv / Re + Kt / 2 * (r - 1) ** 2) / (S0 ** 2 * Q * L)
    return {"dp": rho * N * Q * L / Ss ** 2}
