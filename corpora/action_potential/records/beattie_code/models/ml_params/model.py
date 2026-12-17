"""Maximum-likelihood parameter set of one recording: our port of FindingBestFitsAfterMCMC.m with
GettingAllParameters.m's `[i,v] = max(L); P = T(v,:)` (shared code in ../trace_error/_hh.py)."""
import importlib.util
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("beattie_code_hh", os.path.join(_HERE, "..", "trace_error", "_hh.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

NAMES = ["P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "G"]


def run(inputs, settings):
    ref = settings["exp_ref"] if settings.get("exp_ref") else H.exp_ref_of(inputs["cell"])
    p = H.ml_params(ref)
    return {n: float(v) for n, v in zip(NAMES, p)}
