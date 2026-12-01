# Force at which the Bell unfolding rate equals the Arrhenius refolding rate (exponent / kBT):
# the equilibrium force of the near-equilibrium R3 domain. Solved by bisection on ln(ku/kf).
import math
import os
import importlib.util

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location("_" + name, os.path.join(_here, "..", name, "model.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_arr = _load("arrhenius_refolding_kT")


def log_ratio(F, p, divide_by_kT=True):
    kT = p["kT"]
    ln_ku = math.log(p["ku0"]) + p["dxu"] * F / kT
    I = _arr.exponent_integral(F, p["L0"], p["Lc"], p["A"], kT)
    ln_kf = math.log(p["kf0"]) + (I / kT if divide_by_kT else I)
    return ln_ku - ln_kf


def solve(p, divide_by_kT=True, F_max=100.0):
    lo, hi = 1e-9, F_max
    if log_ratio(lo, p, divide_by_kT) > 0 or log_ratio(hi, p, divide_by_kT) < 0:
        return float("nan")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if log_ratio(mid, p, divide_by_kT) < 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def run(inputs, settings):
    return {"F_eq": solve(inputs, True)}
