# The time constant is minus the inverse slope of the logarithm of the distance to the final value,
# by least squares over n_tau time constants (found by iteration) from the start of the fit.
import numpy as np

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sequential_steady_state_model", Path(__file__).resolve().parent.parent / "sequential_steady_state" / "model.py")
_S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_S)

def fit_tau(y, final, t0, first, n_tau, n):
    tau = first
    for _ in range(60):
        t = np.linspace(t0, t0 + n_tau * tau, int(n))
        new = -1.0 / np.polyfit(t, np.log(np.abs(y(t) - final)), 1)[0]
        done = abs(new - tau) < 1e-10 * tau
        tau = new
        if done:
            break
    return float(tau)


def start_of_fit(step, share):
    """when `share` of the change of the open fraction since the start of the step is over"""
    f0, f1 = step.open(0.0)[0], step.pinf[-1]
    lo, hi = 0.0, 60.0 / -step.w[-2]
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if (step.open(mid)[0] - f0) / (f1 - f0) < share:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def late_time_constants(step, settings):
    t0, first = start_of_fit(step, settings["f_start"]), -1.0 / step.w[-2]
    a = (t0, first, settings["n_tau"], settings["n_points"])
    return fit_tau(step.open, step.pinf[-1], *a), fit_tau(step.gating_current, 0.0, *a)


def run(inputs, settings):
    P, T = _S.params(inputs), inputs["T"]
    s = _S.Step(P, inputs["V"], T, _S.equilibrium(P, inputs["V0"], T))
    tK, tg = late_time_constants(s, settings)
    return {"tau_K": tK, "tau_g": tg}
