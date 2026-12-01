"""ln DI(t) of the 1D model from Eq. 5 as printed: DI = <x>(t)/(v_c t), <x> the first moment of P
returned by telegraph_eq5 (not divided by the total probability, which Eq. 5 does not conserve),
at t = exp(log_t). Natural logarithm, as for e2_log_di."""
import importlib.util
import math
from pathlib import Path

_SRC = Path(__file__).resolve().parent.parent / "telegraph_eq5" / "model.py"


def _base():
    spec = importlib.util.spec_from_file_location("novikova2017_telegraph_eq5", _SRC)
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
