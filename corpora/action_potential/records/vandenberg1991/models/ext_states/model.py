# Extended model (Table 3): state probabilities t ms after a step from equilibrium at V_hold to V.
# Uses the generator of ext_recovery (same state order C1..C5, O, I4, I5, I); solved exactly with
# a matrix exponential.
import importlib.util
import os

from scipy.linalg import expm

_spec = importlib.util.spec_from_file_location(
    "ext_recovery_model", os.path.join(os.path.dirname(__file__), "..", "ext_recovery", "model.py"))
_ext = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ext)


def run(inputs, settings):
    p0 = _ext.equilibrium(inputs, inputs["V_hold"])
    p = p0 @ expm(_ext.generator(inputs, inputs["V"]) * inputs["t"] * 1e-3)
    return {"P_O": float(p[5]), "P_I": float(p[6:].sum())}
