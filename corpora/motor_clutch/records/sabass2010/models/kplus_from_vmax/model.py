"""Binding rate k+/k- whose mean-field friction maximum (Eq. 13) lies at a given speed:
v* = v r/k-, then solve vmax(k+*) = v* for k+* (vmax rises monotonically with k+*).
Below the k+* -> 0 limit of vmax there is no solution (nan)."""
import importlib.util
import math
import os

from scipy import optimize

_spec = importlib.util.spec_from_file_location(
    "sabass2010_mf_vmax", os.path.join(os.path.dirname(__file__), "..", "mf_vmax", "model.py"))
VM = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(VM)


def run(inputs, settings):
    vs = inputs["v"] * inputs["r"] / inputs["kminus"]
    g = lambda lk: math.log(VM.vmax(math.exp(lk))[0]) - math.log(vs)
    lo, hi = math.log(1e-8), math.log(1e6)
    if g(lo) > 0 or g(hi) < 0:
        return {"kratio": float("nan")}
    lk = optimize.brentq(g, lo, hi, xtol=1e-10)
    return {"kratio": math.exp(lk)}
