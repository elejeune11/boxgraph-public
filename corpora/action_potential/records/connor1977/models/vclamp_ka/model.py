# Fig. 6 (p. 90): I_A + I_K of the model membrane after a voltage-clamp step from Vh to V at t = 0.
# Each gate relaxes exponentially from its steady state at Vh to its steady state at V (the Appendix's
# first-order kinetics at a fixed voltage):
#   I(t) = gK n(t)^4 (V - EK) + gA A(t)^3 B(t) (V - EA)
# Units: mV, ms, mmho/cm^2, uA/cm^2.
import importlib.util
import math
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location(f"connor1977_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_hh = _load("hh_gates_shifted")
_ia = _load("ia_gates")


def run(inputs, settings):
    V, Vh, t = inputs["V"], inputs["Vh"], inputs["t"]
    args = (inputs["MSHFT"], inputs["HSHFT"], inputs["NSHFT"], inputs["phi"], inputs["tn_factor"])
    g, g0 = _hh.gates(V, *args), _hh.gates(Vh, *args)
    a, a0 = _ia.ia(V), _ia.ia(Vh)

    def relax(x_inf, x0, tau):
        return x_inf + (x0 - x_inf) * math.exp(-t / tau)

    n = relax(g["n_inf"], g0["n_inf"], g["tau_n"])
    A = relax(a["A_inf"], a0["A_inf"], a["tau_A"])
    B = relax(a["B_inf"], a0["B_inf"], a["tau_B"])
    I = inputs["gK"] * n ** 4 * (V - inputs["EK"]) + inputs["gA"] * A ** 3 * B * (V - inputs["EA"])
    return {"I": I}
