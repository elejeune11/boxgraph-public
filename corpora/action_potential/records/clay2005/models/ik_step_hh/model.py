# I_K of Eq. 3 in a voltage step: n relaxes from its steady state at Vh to that at V (closed form), E_K constant.
# Output in mA/cm^2. The rates are revised_membrane's.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_revised", Path(__file__).parent.parent / "revised_membrane" / "model.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)


def run(inputs, settings):
    p = inputs
    k = M.KNx(p)
    m = M.Membrane(p, k, None, "ohmic", False, background=lambda V: 0.0)
    V, t = p["V"], max(p["t"], 0.0)
    a, b = k.rates(V)
    n0, n1 = k.steady(p["Vh"])[0], a / (a + b)
    n = n1 + (n0 - n1) * M.math.exp(-(a + b) * t)
    return {"I": 1e-3 * m.i_k(V, k.open([n]), 0.0)}
