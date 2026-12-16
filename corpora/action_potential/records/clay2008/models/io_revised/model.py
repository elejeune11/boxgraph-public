# I_o = n_oo^4(V; V_o) * (delta q N_K) * GHK[(V-E_K)] (p. 3). Units: mV, mA/cm^2.
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location(f"clay2008_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_n = _load("ninf4")
_g = _load("ghk_normalization")


def run(inputs, settings):
    V = inputs["V"]
    return {"Io": _n.n_inf(V, inputs["Vo"]) ** 4 * inputs["Isat"] * _g.ghk(V, inputs["EK"], inputs["kTq"])}
