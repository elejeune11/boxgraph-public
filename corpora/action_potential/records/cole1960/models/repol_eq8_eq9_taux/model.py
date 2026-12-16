import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "cole1960_repol_eq8_eq9", Path(__file__).resolve().parent.parent / "repol_eq8_eq9" / "model.py")
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def run(inputs, settings):
    xs = list(inputs["at"]["x"])
    ys = []
    for x in xs:
        a = _base._lookup(inputs["n0_over_ninf"], x)
        k = _base._lookup(inputs["tau_over_taux"], x)  # exp(-x t/tau_x) = exp(-x (tau/tau_x) t/tau)
        ys.append(100.0 * _base.max_difference(a, inputs["p"], x, k, settings["dt"], settings["t_max"]))
    return {"diff": {"x": xs, "y": ys}}
