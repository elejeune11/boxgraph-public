# Clamped rod (beta = 0) at a given temperature tau: the boundary value problem of Eqs. (8)-(12),
# solved by the shooting solver of postbuckling_ss in its tau-controlled clamped mode (unknowns m
# and p), giving the characteristic quantities of Eqs. (21)-(24) as plotted against tau in
# Figs. 3, 4 and 6.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "li2000_postbuckling_ss", Path(__file__).resolve().parent.parent / "postbuckling_ss" / "model.py")
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    r = _core.solve("cl_tau", inputs["lam"], inputs["tau"], rtol=settings.get("rtol", 1e-10),
                    n_cont=int(settings.get("n_cont", 10)))
    return {"f": r["f"], "delta": r["delta"], "m": r["m"]}
