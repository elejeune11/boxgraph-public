# Points of the boundary b = 0 (Fig. 7b) for a given modulus parameter 1/mu_R, as plotted in
# Fig. 8 (p. 12): the substrate pre-stretch r0S at which b of model bilayer_postbifurcation_A10
# vanishes, and the film and substrate stretch ratios at bifurcation there,
#   (r_F)_C = 1/(1 - eps_C)^2 (Eq. 4.1),  (r_S)_C = r0S/(1 - eps_C)^2 (Eq. 4.2),
# as in model stability_boundary_b0, which solves the same condition for 1/mu_R at given r0S.
# Along the boundary b falls through zero as r0S grows (Fig. 6: b falls with r0S). The root is
# bracketed on a grid of r0S (settings r_grid) and refined by safeguarded regula falsi; only the
# sign of b is used, so an overall factor in the b formula does not move the boundary.
import importlib.util
import math
from pathlib import Path


def _bilayer():
    p = Path(__file__).resolve().parent.parent / "bilayer_postbifurcation_A10" / "model.py"
    spec = importlib.util.spec_from_file_location("hutchinson2013_bilayer", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(inputs, settings):
    s = {"r_lo": 1.0, "r_hi": 2.2, "n_grid": 7, "n_root": 10, **settings}
    B = _bilayer()
    sub = {k: v for k, v in s.items() if k not in ("r_lo", "r_hi", "n_grid", "n_root")}
    inv = float(inputs["inv_muR"])

    def b_of(r):
        return B.run({"r0S": r, "inv_muR": inv}, sub)["b"]

    n = int(s["n_grid"])
    grid = [s["r_lo"] + (s["r_hi"] - s["r_lo"]) * i / (n - 1) for i in range(n)]
    lo = flo = hi = fhi = None
    prev = (grid[0], b_of(grid[0]))
    for r in grid[1:]:
        fr = b_of(r)
        if prev[1] > 0 > fr:
            lo, flo, hi, fhi = prev[0], prev[1], r, fr
            break
        prev = (r, fr)
    if lo is None:
        return {"r0S_b0": None, "rF_C": None, "rS_C": None}
    for _ in range(int(s["n_root"])):
        x = lo - flo * (hi - lo) / (fhi - flo)
        if not (lo + 0.1 * (hi - lo) < x < hi - 0.1 * (hi - lo)):
            x = 0.5 * (lo + hi)
        fx = b_of(x)
        if fx > 0:
            lo, flo = x, fx
        else:
            hi, fhi = x, fx
    r0S = lo - flo * (hi - lo) / (fhi - flo)
    eps = B.run({"r0S": r0S, "inv_muR": inv}, sub)["eps_C"]
    if not math.isfinite(eps):
        return {"r0S_b0": None, "rF_C": None, "rS_C": None}
    return {"r0S_b0": r0S, "rF_C": 1 / (1 - eps) ** 2, "rS_C": r0S / (1 - eps) ** 2}
