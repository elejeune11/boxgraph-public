# The fit of gating_trace_time_constant, applied to the three traces of Fig. 6A from where less than f_start of the
# change seen in the trace is left. The result is given at the points of Fig. 6B with the same D.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "gating_trace_time_constant_model", Path(__file__).resolve().parent.parent / "gating_trace_time_constant" / "model.py")
_F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_F)


def run(inputs, settings):
    x = list(inputs["at"]["x"])
    y = [None] * len(x)
    for k in ("a", "b", "c"):
        I, D = inputs["I_" + k], inputs["D_" + k]
        top = max(abs(q) for q in I["y"])
        start = min(t for t, q in zip(I["x"], I["y"]) if abs(q) < settings["f_start"] * top)
        i = min(range(len(x)), key=lambda j: abs(x[j] - D))
        if abs(x[i] - D) <= settings["tolerance"] * D:
            y[i] = 1e3 * _F.fit_tau(I["x"], I["y"], start, settings["t_end"])
    return {"tau": {"x": x, "y": y}}
