# Where the two-bound-state catch bond is most stable: the largest mean lifetime over load in each
# direction, the load at which it occurs for the pointed (-) direction, and the ratio of the two maxima.
# Uses the mean lifetime of catch_bond_two_state, scanned on a grid of loads.

import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "huang2017_catch_bond_two_state", os.path.join(_here, "..", "catch_bond_two_state", "model.py"))
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    dF = float(settings.get("dF", 0.01))
    Fmax = float(settings.get("F_scan", 40.0))
    n = int(round(Fmax / dF))
    best_m, F_m = -1.0, 0.0
    best_p = -1.0
    for i in range(1, n + 1):
        f = i * dF
        tm = _base.mean_lifetime(inputs, -f)
        if tm > best_m:
            best_m, F_m = tm, f
        tp = _base.mean_lifetime(inputs, f)
        if tp > best_p:
            best_p = tp
    return {"F_peak": F_m, "tau_peak_m": best_m, "tau_peak_p": best_p, "ratio": best_m / best_p}
