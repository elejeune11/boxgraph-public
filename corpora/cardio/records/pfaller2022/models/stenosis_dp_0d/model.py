# Steady flow through one stenosed 0D element: Delta P = R Q (Eq. 15) with the Poiseuille
# resistance of Eq. 16 at the stenosis radius r = sqrt(Ss/pi), augmented by the expansion
# resistance of Eq. 17 (p. 6). In steady flow the inductance and capacitance of Eq. 16 do not act. cgs.
import math


def run(inputs, settings):
    rho, mu, Kt = inputs["rho"], inputs["mu"], inputs["Kt"]
    S0, Ss, l, Q = inputs["S0"], inputs["Ss"], inputs["l"], inputs["Q"]
    rad = math.sqrt(Ss / math.pi)
    R = 8.0 * mu * l / (math.pi * rad ** 4)
    R_exp = Kt * rho / (2.0 * S0 ** 2) * (S0 / Ss - 1.0) ** 2 * abs(Q)
    return {"dp": (R + R_exp) * Q}


def symbolic():
    import sympy as sp
    rho, mu, Kt, S0, Ss, l, Q = sp.symbols("rho mu Kt S0 Ss l Q", positive=True)
    rad = sp.sqrt(Ss / sp.pi)
    R = 8 * mu * l / (sp.pi * rad ** 4)
    R_exp = Kt * rho / (2 * S0 ** 2) * (S0 / Ss - 1) ** 2 * sp.Abs(Q)
    return {"dp": (R + R_exp) * Q}
