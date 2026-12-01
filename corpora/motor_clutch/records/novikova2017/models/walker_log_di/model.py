"""ln DI(t) of the discrete walker of Eqs. 3-4: DI = <x>(t)/(v_c t), <x> the first moment returned by
walker_eqs34, at t = exp(log_t) (rounded to whole steps of Dt there). Natural logarithm, as for
e2_log_di."""
import importlib.util
import math
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "walker_eqs34" / "model.py"


def _base():
    spec = importlib.util.spec_from_file_location("novikova2017_walker_eqs34", _SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    t = math.exp(inputs["log_t"])
    base = {k: inputs[k] for k in ("lam_soft", "lam_stiff", "x_lo", "x_hi", "vc", "Dt")}
    base["t"] = t
    mx = _base().run(base, {})["mean_x"]
    di = mx / (inputs["vc"] * t)
    return {"log_DI": math.log(di) if di > 0 else float("nan")}
