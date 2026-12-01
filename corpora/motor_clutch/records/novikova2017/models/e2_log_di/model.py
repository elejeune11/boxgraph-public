"""ln DI(t) of the 1D model from Eqs. E2: DI = <x>(t)/(v_c t) (Eq. 2 in 1D), <x> the first moment
returned by telegraph_e2, at t = exp(log_t). The logarithm is natural (Mathematica's Log, the
axis label 'log'); see the choice question on it."""
import importlib.util
import math
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "telegraph_e2" / "model.py"


def _base():
    spec = importlib.util.spec_from_file_location("novikova2017_telegraph_e2", _SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    t = math.exp(inputs["log_t"])
    base = {k: inputs[k] for k in ("lam_soft", "lam_stiff", "x_lo", "x_hi", "vc")}
    base["t"] = t
    mx = _base().run(base, {"dt": float(settings["dt"])})["mean_x"]
    di = mx / (inputs["vc"] * t)
    return {"log_DI": math.log(di) if di > 0 else float("nan")}
