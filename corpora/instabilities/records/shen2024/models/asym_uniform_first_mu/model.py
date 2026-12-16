# Fig. 3, '1st order approximation': the leading terms of Eqs. 21 and 19,
# eps_cr = 3^(2/3)(1-nu)^(4/3)/(6-8nu)^(2/3) r_m^(2/3) and (kh_f)_cr = g1 r_m^(1/3),
# written in mu_f/mu_s (r_m = 1/(mu_f/mu_s)) and with L_crw/h_f = 2 pi/(kh_f)_cr.
# Coefficients from asym_strain_eq21 and asym_kh_eq19.
import importlib.util
import math
import pathlib

_here = pathlib.Path(__file__).resolve().parent.parent


def _load(name):
    spec = importlib.util.spec_from_file_location(f"shen2024_{name}", _here / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_eps = _load("asym_strain_eq21")
_kh = _load("asym_kh_eq19")


def run(inputs, settings):
    rm = 1.0 / inputs["mu_ratio"]
    nu = inputs["nu"]
    a = _eps.coeffs(nu)[0]
    g1 = _kh.coeffs(nu)[0]
    return {"eps": a * rm ** (2 / 3), "wavelength": 2 * math.pi / (g1 * rm ** (1 / 3))}


def symbolic():
    import sympy as sp
    mr, nu = sp.symbols("mu_ratio nu", positive=True)
    R = sp.Rational
    rm = 1 / mr
    a = 3 ** R(2, 3) * (1 - nu) ** R(4, 3) / (6 - 8 * nu) ** R(2, 3)
    g1 = 2 ** R(2, 3) * 3 ** R(1, 3) * ((nu - 1) ** 2 / (3 - 4 * nu)) ** R(1, 3)
    return {"eps": a * rm ** R(2, 3), "wavelength": 2 * sp.pi / (g1 * rm ** R(1, 3))}
