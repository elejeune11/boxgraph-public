# The iterates of the Section 2.1 iteration of Gupta et al. (2009) (Tables 7 and 8): the load parameter
# after iteration k. Iteration 1 is step (i) (lambda_L); iteration k > 1 is the (k-1)-th pass of steps (ii)-(iv).
import importlib.util
from pathlib import Path

_p = Path(__file__).resolve().parent.parent / "fe_slender" / "model.py"
_s = importlib.util.spec_from_file_location("gupta2009_fe_core", _p)
fe = importlib.util.module_from_spec(_s)
_s.loader.exec_module(fe)


def run(inputs, settings):
    res = fe.solve(settings["bc"], int(round(inputs["N"])), inputs["a_r"], settings.get("u_variation", "cubic"),
                   **fe.iter_kw(settings))
    k = int(round(inputs["k_iter"]))
    hist = res["history"]
    # an iteration the solver never reached (it had stopped) has no value
    return {"lam_k": hist[k - 1] if 1 <= k <= len(hist) else None}
