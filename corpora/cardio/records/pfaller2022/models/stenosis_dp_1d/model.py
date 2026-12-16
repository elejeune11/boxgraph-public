# Steady Eq. 8 through a uniform segment of area Ss and length L: (S/rho) dp/dz = - N Q/S,
# so the drop p_in - p_out = rho N Q L / Ss^2, with N from Eq. 14 as printed (Q0 = Q1 = Q).
# Re = rho U0 D0 / mu with U0 = Q/S0, S0 = pi D0^2/4 (as stenosis_N_eq14). cgs: dyne/cm^2.
import math


def _N(rho, mu, Kt, D0, r, L, Q0, Q1):
    S0 = math.pi * D0 ** 2 / 4.0
    Ss = S0 / r
    Re = rho * (Q0 / S0) * D0 / mu
    Kv = 32.0 * (L / D0) * r ** 2
    return -(Ss ** 2) * Q0 ** 2 * (Kv / Re + Kt / 2.0 * (r - 1.0)) / (S0 ** 2 * Q1 * L)


def run(inputs, settings):
    rho, mu, Kt = inputs["rho"], inputs["mu"], inputs["Kt"]
    D0, r, L, Q = inputs["D0"], inputs["r"], inputs["L"], inputs["Q"]
    Ss = math.pi * D0 ** 2 / 4.0 / r
    N = _N(rho, mu, Kt, D0, r, L, Q, Q)
    return {"dp": rho * N * Q * L / Ss ** 2}


def symbolic():
    import sympy as sp
    rho, mu, Kt, D0, r, L, Q = sp.symbols("rho mu Kt D0 r L Q", positive=True)
    S0 = sp.pi * D0 ** 2 / 4
    Ss = S0 / r
    Re = rho * (Q / S0) * D0 / mu
    Kv = 32 * (L / D0) * r ** 2
    N = -(Ss ** 2) * Q ** 2 * (Kv / Re + Kt / 2 * (r - 1)) / (S0 ** 2 * Q * L)
    return {"dp": rho * N * Q * L / Ss ** 2}
