# Simply supported rod (m = 0) at a given temperature tau: the boundary value problem of
# Eqs. (8)-(12), solved by the shooting solver of postbuckling_ss in its tau-controlled mode
# (unknowns beta and p), giving the characteristic quantities of Eqs. (21)-(24) as plotted
# against tau in Figs. 3-5.
import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "li2000_postbuckling_ss", Path(__file__).resolve().parent.parent / "postbuckling_ss" / "model.py")
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    r = _core.solve("ss_tau", inputs["lam"], inputs["tau"], rtol=settings.get("rtol", 1e-10),
                    n_cont=int(settings.get("n_cont", 10)))
    return {"f": r["f"], "delta": r["delta"], "beta": math.degrees(r["beta"])}
