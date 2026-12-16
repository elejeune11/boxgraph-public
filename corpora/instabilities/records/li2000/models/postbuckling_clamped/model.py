# Clamped immovable ends (beta = 0, m given): the same boundary value problem, Eqs. (8)-(12),
# solved by the shooting solver of the simply supported model of this record.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "li2000_postbuckling_ss", Path(__file__).resolve().parent.parent / "postbuckling_ss" / "model.py")
_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_core)


def run(inputs, settings):
    r = _core.solve("cl_m", inputs["lam"], inputs["m"], rtol=settings.get("rtol", 1e-10),
                    n_cont=int(settings.get("n_cont", 10)))
    return {"f": r["f"], "tau_ratio": r["tau"] / inputs["tau_cr"], "p_ratio": r["p"] / inputs["tau_cr"],
            "tau": r["tau"], "delta": r["delta"]}
