import importlib.util
import math
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "novikova2013_barrier_eq6", os.path.join(_here, "..", "barrier_eq6", "model.py"))
_b = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b)


def run(inputs, settings):
    dU = _b.barrier(inputs["Phi"], inputs["Nt"], inputs["gamma"], inputs["phi_c"], inputs["phi_s"])
    return {"tau": inputs["tau0"] * math.exp(dU / inputs["Ustar"])}
