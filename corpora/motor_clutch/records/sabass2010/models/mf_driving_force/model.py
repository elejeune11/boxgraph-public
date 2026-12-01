"""Mean-field equation of motion, Eq. 10, <v> = F_D/xi - N f(<v>)/xi, written for F_D:
F_D* = xi* <v>* + N f*(<v>*) with f* from Eq. 13 (mf_friction)."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "sabass2010_mf_friction", os.path.join(os.path.dirname(__file__), "..", "mf_friction", "model.py"))
MF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MF)


def run(inputs, settings):
    _, f = MF.mean_field(inputs["v"], inputs["kp"])
    return {"FD": inputs["xi"] * inputs["v"] + inputs["N"] * f}
