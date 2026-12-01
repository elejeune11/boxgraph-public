import importlib.util
import math
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "novikova2013_equilibria_eq7", os.path.join(_here, "..", "equilibria_eq7", "model.py"))
_eq = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_eq)


def run(inputs, settings):
    Kecm = inputs["E"] * 1e3 * inputs["L"] * 1e-6           # kPa * um -> N/m
    Keff = 1.0 / (1.0 / Kecm + 1.0 / inputs["Kcsk"])         # Eq. 14
    F = math.sqrt(2.0 * inputs["Wmax"] * 1e-15 * Keff)        # Eq. 17, in N
    Phi = F / (inputs["fstar"] * 1e-12)
    _, Ns = _eq.roots(Phi, inputs["Nt"], inputs["gamma"], inputs["phi_c"], inputs["phi_s"])
    return {"frac": Ns / inputs["Nt"]}
