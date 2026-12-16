# Fig. 3, 'Higher order approximation': Eqs. 21-22 (critical strain) and 19-20 (critical
# wavenumber) as printed, written in mu_f/mu_s (r_m = 1/(mu_f/mu_s)) and with the wavelength
# L_crw/h_f = 2 pi/(kh_f)_cr, the quantities Fig. 3 plots. Coefficients from asym_strain_eq21 and
# asym_kh_eq19.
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
    eps = _eps.run({"rm": rm, "nu": nu}, {})["eps"]
    kh = _kh.run({"rm": rm, "nu": nu}, {})["kh"]
    return {"eps": eps, "wavelength": (2 * math.pi / kh) if kh > 0 else None}
