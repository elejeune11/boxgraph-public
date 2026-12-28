# From the steady state at the holding potential, through the prepulse, to the test step.
# The ionic current is taken as proportional to the open fraction (one potential, one driving force).
import numpy as np

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sequential_steady_state_model", Path(__file__).resolve().parent.parent / "sequential_steady_state" / "model.py")
_S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_S)

def step_from(P, T, V_hold, V_pre, t_pre, V):
    p = _S.equilibrium(P, V_hold, T)
    if t_pre > 0:
        p = _S.Step(P, V_pre, T, p).p(t_pre)[0]
    return _S.Step(P, V, T, p)


def peak(step):
    """time and size of the largest gating current after the start of the step"""
    span = 5.0 / -step.w[-2]
    lo, hi = 0.0, span
    for _ in range(6):
        t = np.linspace(lo, hi, 301)
        g = step.gating_current(t)
        i = int(np.argmax(g))
        lo, hi = t[max(i - 1, 0)], t[min(i + 1, len(t) - 1)]
    return float(t[i]), float(g[i])


def run(inputs, settings):
    P, T = _S.params(inputs), inputs["T"]
    s = step_from(P, T, inputs["V_hold"], inputs["V_pre"], inputs["t_pre"], inputs["V"])
    ref = step_from(P, T, inputs["V_hold"], inputs["V_pre"], inputs["t_ref"], inputs["V"])
    return {"I_K": float(s.open(inputs["t"])[0] / s.pinf[-1]),
            "I_g": float(s.gating_current(inputs["t"])[0]) / peak(ref)[1]}
