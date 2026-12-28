import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sequential_on_time_constants_model", Path(__file__).resolve().parent.parent / "sequential_on_time_constants" / "model.py")
_S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_S)

def run(inputs, settings):
    M = _S._S
    P, T = M.params(inputs), inputs["T"]
    s = M.Step(P, inputs["V"], T, M.equilibrium(P, inputs["V0"], T))
    a = (settings["t_skip"], -1.0 / s.w[-2], settings["n_tau"], settings["n_points"])
    return {"tau_K": _S.fit_tau(s.open, s.pinf[-1], *a), "tau_g": _S.fit_tau(s.gating_current, 0.0, *a)}
