import numpy as np

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "sequential_currents_model", Path(__file__).resolve().parent.parent / "sequential_currents" / "model.py")
_C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_C)


def run(inputs, settings):
    P, T = _C._S.params(inputs), inputs["T"]
    steps = [_C.step_from(P, T, inputs["V_hold"], inputs["V_pre"], t, inputs["V"]) for t in (0.0, inputs["t_pre"])]
    top = _C.peak(steps[1])[1]

    def best(curve, f):
        x, y = np.array(curve["x"], float), np.array(curve["y"], float)
        k = np.geomspace(1.0 / settings["k_max"], settings["k_max"], int(settings["n_grid"]))
        for _ in range(4):
            e = [float(np.sum((f(q * x) - y) ** 2)) for q in k]
            i = int(np.argmin(e))
            k = np.geomspace(k[max(i - 1, 0)], k[min(i + 1, len(k) - 1)], 41)
        return float(k[len(k) // 2])

    ionic = [lambda t, s=s: s.open(t) / s.pinf[-1] for s in steps]
    gating = [lambda t, s=s: s.gating_current(t) / top for s in steps]
    return {"k_K": best(inputs["K"], ionic[0]), "k_K_pp": best(inputs["K_pp"], ionic[1]),
            "k_g": best(inputs["g"], gating[0]), "k_g_pp": best(inputs["g_pp"], gating[1])}
