# I_K of Eq. 4 after a second voltage step (the protocol of Fig. 1): n relaxes at Vp for tp from its steady state at Vh, then at V
# (closed form), E_K constant. Output in mA/cm^2.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_ikrev", Path(__file__).parent.parent / "ik_step_revised" / "model.py")
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)
M = S.M


def run(inputs, settings):
    p = inputs
    k = M.KNx(p)
    m = M.Membrane(p, k, None, "ghk", False, background=lambda V: 0.0)
    n = k.steady(p["Vh"])[0]
    for V, t in ((p["Vp"], p["tp"]), (p["V"], max(p["t"], 0.0))):
        a, b = k.rates(V)
        n = a / (a + b) + (n - a / (a + b)) * M.math.exp(-(a + b) * t)
    return {"I": 1e-3 * m.i_k(p["V"], k.open([n]), 0.0)}
