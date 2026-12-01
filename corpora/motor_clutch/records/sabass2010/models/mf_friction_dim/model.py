"""Eqs. 11-13 in physical units: the dimensionless mean-field law of mf_friction with
v* = v r/k-, k+* = k+/k-, and f = f* kappa/r."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "sabass2010_mf_friction", os.path.join(os.path.dirname(__file__), "..", "mf_friction", "model.py"))
MF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MF)


def run(inputs, settings):
    vs = inputs["v"] * inputs["r"] / inputs["kminus"]          # nm/s * 1/nm / (1/s)
    kps = inputs["kplus"] / inputs["kminus"]
    p0, fs = MF.mean_field(vs, kps)
    f = fs * inputs["kappa"] / inputs["r"]                      # pN/nm / (1/nm) = pN
    return {"f": f, "F": inputs["N"] * f, "p0": p0}
