# The ionic current in the second pulse, counted from its final level: A (p_O(t)/p_O(inf) - 1), p_O of the 16-state
# model. The size A, the final current of the axon, is not printed; it is the one least-squares constant.
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "sequential_steady_state_model", Path(__file__).resolve().parent.parent / "sequential_steady_state" / "model.py")
_S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_S)


def run(inputs, settings):
    P, T = _S.params(inputs), inputs["T"]
    p = _S.equilibrium(P, inputs["V_hold"], T)
    p = _S.Step(P, inputs["V_cond"], T, p).p(inputs["t_cond"])[0]
    p = _S.Step(P, inputs["V_gap"], T, p).p(inputs["D"])[0]
    s = _S.Step(P, inputs["V"], T, p)
    x, y = np.array(inputs["I"]["x"], float), np.array(inputs["I"]["y"], float)
    f = s.open(x) / s.pinf[-1] - 1.0
    k = x >= settings["t_skip"]
    A = float(f[k] @ y[k] / (f[k] @ f[k]))
    return {"I_rel": {"x": x.tolist(), "y": (A * f).tolist()}}
