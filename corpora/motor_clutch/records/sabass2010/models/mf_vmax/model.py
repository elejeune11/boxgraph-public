"""Location of the maximum of the mean-field friction N f*(<v>*) (Eq. 13) at a given k+*.
N only scales f*, so the location depends on k+* alone. Maximised over ln v* by a bounded
scalar search; the grid scan first picks the bracket."""
import importlib.util
import math
import os

from scipy import optimize

_spec = importlib.util.spec_from_file_location(
    "sabass2010_mf_friction", os.path.join(os.path.dirname(__file__), "..", "mf_friction", "model.py"))
MF = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(MF)


def vmax(kp, lo=-6.0, hi=14.0):
    grid = [lo + (hi - lo) * i / 200 for i in range(201)]
    vals = [MF.mean_field(math.exp(u), kp)[1] for u in grid]
    i = max(range(len(grid)), key=lambda j: vals[j])
    a, b = grid[max(i - 1, 0)], grid[min(i + 1, len(grid) - 1)]
    res = optimize.minimize_scalar(lambda u: -MF.mean_field(math.exp(u), kp)[1], bounds=(a, b),
                                   method="bounded", options={"xatol": 1e-10})
    return math.exp(res.x), -res.fun


def run(inputs, settings):
    v, f = vmax(inputs["kp"])
    return {"vmax": v, "fmax_bond": f}
