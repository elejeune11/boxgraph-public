# Eqs. 46-47 and Table 3 (first row), in the two-dimensional moduli.
import math


def run(inputs, settings):
    R, nu = inputs["Ef_over_Es"], inputs["nu_s"]
    p = (3 - nu) * (1 + nu)
    kh = (12 / (R * p)) ** (1 / 3)
    eps = (3 / (2 * R * p)) ** (2 / 3)
    return {"kcr_h": kh, "eps_cr": eps, "g_cr": eps / (1 - eps), "lcr_over_h": 2 * math.pi / kh}


def symbolic():
    import sympy as sp
    R, nu = sp.symbols("Ef_over_Es nu_s", positive=True)
    p = (3 - nu) * (1 + nu)
    kh = (12 / (R * p)) ** sp.Rational(1, 3)
    eps = (sp.Rational(3, 2) / (R * p)) ** sp.Rational(2, 3)
    return {"kcr_h": kh, "eps_cr": eps, "g_cr": eps / (1 - eps), "lcr_over_h": 2 * sp.pi / kh}
