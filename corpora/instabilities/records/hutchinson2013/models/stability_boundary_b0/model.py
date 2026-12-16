# Boundary between stable (b > 0) and unstable (b < 0) wrinkling bifurcation (Fig. 7b, p. 11):
# for a given substrate pre-stretch r0S, the modulus parameter 1/mu_R = lambda3 mu_F/mu_S at
# which the initial post-bifurcation coefficient b of model bilayer_postbifurcation_A10 is zero.
# The root is found by bisection in log(1/mu_R); b changes sign from negative (small 1/mu_R)
# to positive. Only the sign of b is used, so an overall factor in the b formula does not
# move the boundary.
import importlib.util
import math
from pathlib import Path

import mpmath as mp


def _bilayer():
    p = Path(__file__).resolve().parent.parent / "bilayer_postbifurcation_A10" / "model.py"
    spec = importlib.util.spec_from_file_location("hutchinson2013_bilayer", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    s = {"inv_lo": 1.05, "inv_hi": 20.0, "n_root": 14, **settings}
    B = _bilayer()
    sub = {k: v for k, v in s.items() if k not in ("inv_lo", "inv_hi", "n_root")}
    r0S = inputs["r0S"]

    def b_of(inv):
        return B.run({"r0S": r0S, "inv_muR": inv}, sub)

    lo, hi = math.log(s["inv_lo"]), math.log(s["inv_hi"])
    flo, fhi = b_of(math.exp(lo))["b"], b_of(math.exp(hi))["b"]
    if not (flo < 0 < fhi):
        return {"inv_muR_b0": None, "rF_C": None, "rS_C": None}
    for _ in range(int(s["n_root"])):
        # regula falsi step, safeguarded by bisection
        x = lo - flo * (hi - lo) / (fhi - flo)
        if not (lo + 0.1 * (hi - lo) < x < hi - 0.1 * (hi - lo)):
            x = 0.5 * (lo + hi)
        fx = b_of(math.exp(x))["b"]
        if fx < 0:
            lo, flo = x, fx
        else:
            hi, fhi = x, fx
    x = lo - flo * (hi - lo) / (fhi - flo)
    out = b_of(math.exp(x))
    eps = out["eps_C"]
    return {"inv_muR_b0": math.exp(x), "rF_C": 1 / (1 - eps) ** 2, "rS_C": r0S / (1 - eps) ** 2}
