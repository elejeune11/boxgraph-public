# Uses the state enumeration of q_fig7_equilibrium (the same Fig. 7 scheme).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "q_fig7_equilibrium_model", Path(__file__).resolve().parent.parent / "q_fig7_equilibrium" / "model.py")
_Q = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_Q)


def run(inputs, settings):
    return {"Po": _Q.po(inputs, inputs["V"]) / _Q.po(inputs, inputs["V_norm"])}
