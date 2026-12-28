import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sequential_on_time_constants_model", Path(__file__).resolve().parent.parent / "sequential_on_time_constants" / "model.py")
_S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_S)

def run(inputs, settings):
    M = _S._S
    P, T = M.params(inputs), inputs["T"]
    p = M.equilibrium(P, inputs["V_hold"], T)
    p = M.Step(P, inputs["V_cond"], T, p).p(inputs["t_cond"])[0]
    p = M.Step(P, inputs["V_gap"], T, p).p(inputs["D"])[0]
    return {"tau_K": 1e3 * _S.late_time_constants(M.Step(P, inputs["V"], T, p), settings)[0]}
