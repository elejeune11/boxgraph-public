# e-fold voltage of fo between f_min and f_max: least squares of ln fo on V at evenly spaced V.
import numpy as np

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sequential_steady_state_model", Path(__file__).resolve().parent.parent / "sequential_steady_state" / "model.py")
_S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_S)

def run(inputs, settings):
    P, T = _S.params(inputs), inputs["T"]

    def at(level):
        lo, hi = -300.0, 300.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if _S.equilibrium(P, mid, T)[-1] < level:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    V = np.linspace(at(settings["f_min"]), at(inputs["f_max"]), int(settings["n_points"]))
    f = np.array([_S.equilibrium(P, v, T)[-1] for v in V])
    return {"s": float(1.0 / np.polyfit(V, np.log(f), 1)[0])}
