# K = (ru/rb) / (pi R^2 rho_l); R in nm, rho_l in 1/um^2: nm^2 / um^2 = 1e-6.
import math


def run(inputs, settings):
    return {"K": inputs["ru_rb"] / (math.pi * inputs["R_rl"] ** 2 * 1e-6 * inputs["rho_l"])}


def symbolic():
    import sympy as sp
    ru_rb, R_rl, rho_l = sp.symbols("ru_rb R_rl rho_l", positive=True)
    return {"K": ru_rb / (sp.pi * R_rl**2 * sp.Rational(1, 10**6) * rho_l)}
