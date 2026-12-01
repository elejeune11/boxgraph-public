# Steady state of the Eq. 6 kinetics (clutch_kinetics_eq6) expressed against the steady-state
# force per linkage, as Figs. 4 and 5B-D plot it: the paper varies F0 and plots each steady state at
# its own force F = F0/(1 + f1 L) (Eq. 5). This finds the F0 whose steady state has the force F
# (a root search on log F0 between F and F(1 + f1 [A]T), where 0 <= L <= 1), then returns that
# steady state. Where several F0 give the same F the lowest is taken.
import importlib.util
import math
from pathlib import Path

from scipy.optimize import brentq

_spec = importlib.util.spec_from_file_location(
    "macdonald2008_clutch_kinetics_eq6_for_force", Path(__file__).resolve().parent.parent / "clutch_kinetics_eq6" / "model.py")
_kin = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_kin)


def solve_at_force(inputs, settings, corrected_turnover=False):
    F = float(inputs["F"])
    base = dict(inputs)

    def state(lnF0):
        base["F0"] = math.exp(lnF0)
        return _kin.solve(base, settings, corrected_turnover=corrected_turnover)

    def g(lnF0):
        return math.log(state(lnF0)["F"]) - math.log(F)

    lo = math.log(F)
    hi = math.log(F * (1.0 + inputs["f1"] * inputs["AT"]) * 1.001)
    # scan upwards from F0 = F and stop at the first sign change (the lowest F0 that gives F)
    n = int(settings["n_grid"])
    grid = [lo + (hi - lo) * i / (n - 1) for i in range(n)]
    prev = g(grid[0])
    root = grid[0] if prev == 0.0 else None
    for i in range(1, n):
        if root is not None:
            break
        cur = g(grid[i])
        if cur == 0.0:
            root = grid[i]
        elif prev * cur < 0:
            root = brentq(g, grid[i - 1], grid[i], xtol=float(settings["xtol"]))
        prev = cur
    if root is None:
        raise RuntimeError("no F0 gives this steady-state force")
    out = state(root)
    out["F0"] = math.exp(root)
    return out


def run(inputs, settings):
    s = solve_at_force(inputs, settings)
    return {"L": s["L"], "AC_frac": s["AC_frac"], "turnover": s["turnover"], "F0": s["F0"]}
