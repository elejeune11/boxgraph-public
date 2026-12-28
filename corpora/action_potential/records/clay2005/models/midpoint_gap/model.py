# How far the midpoint of m_oo^3 (HH) lies positive to that of the modified n_oo^4 (p. 70): each is where the curve is 1/2.
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_kact", Path(__file__).parent.parent / "k_activation" / "model.py")
K = importlib.util.module_from_spec(_s)
_s.loader.exec_module(K)

_s2 = importlib.util.spec_from_file_location("clay2005_naact", Path(__file__).parent.parent / "na_activation" / "model.py")
N = importlib.util.module_from_spec(_s2)
_s2.loader.exec_module(N)


def half(f):
    lo, hi = -91.0, 41.0
    for _ in range(70):
        m = 0.5 * (lo + hi)
        if f(m) < 0.5:
            lo = m
        else:
            hi = m
    return 0.5 * (lo + hi)


def run(inputs, settings):
    return {"gap": half(lambda V: N.value(V, inputs)) - half(lambda V: K.value(V, inputs))}
