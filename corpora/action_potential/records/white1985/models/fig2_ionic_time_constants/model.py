# The fit of gating_trace_time_constant, applied to the two ionic traces of Fig. 2. The sign of the drawn tail does not matter.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "gating_trace_time_constant_model", Path(__file__).resolve().parent.parent / "gating_trace_time_constant" / "model.py")
_F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_F)


def run(inputs, settings):
    out = {}
    for k in ("on", "off"):
        I = inputs["I_" + k]
        tau = _F.fit_tau(I["x"], I["y"], settings["t_start_" + k], settings["t_end"])
        out["tau_" + k] = _F.at_points(inputs["at_" + k], inputs["V_" + k], tau, settings["tolerance"])
    return out
