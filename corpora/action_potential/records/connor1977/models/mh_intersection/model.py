# Height at which the m_oo and h_oo curves of the (shifted) squid sodium system intersect (pp. 85, 101).
# m_oo rises and h_oo falls with V, so they cross once; found by bisection on m_oo - h_oo.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("connor1977_hh_gates", Path(__file__).parent.parent / "hh_gates_shifted" / "model.py")
_hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_hh)


def run(inputs, settings):
    ms, hs = inputs["MSHFT"], inputs["HSHFT"]

    def d(V):
        g = _hh.gates(V, ms, hs, 0.0, 1.0, 1.0)
        return g["m_inf"] - g["h_inf"]

    a, b = -200.0, 200.0
    for _ in range(200):
        c = 0.5 * (a + b)
        if d(c) < 0:
            a = c
        else:
            b = c
    V = 0.5 * (a + b)
    return {"x": _hh.gates(V, ms, hs, 0.0, 1.0, 1.0)["m_inf"]}
