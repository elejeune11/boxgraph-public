import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sequential_currents_model", Path(__file__).resolve().parent.parent / "sequential_currents" / "model.py")
_C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_C)


def run(inputs, settings):
    P = _C._S.params(inputs)
    s = _C.step_from(P, inputs["T"], inputs["V_hold"], inputs["V_pre"], inputs["t_pre"], inputs["V"])
    return {"t_peak": _C.peak(s)[0]}
