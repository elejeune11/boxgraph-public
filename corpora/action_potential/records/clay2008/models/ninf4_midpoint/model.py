# Midpoint of n_oo^4(V): solve n_oo(V)^4 = 0.5 by bisection on [-150, 150] mV (n_oo rises monotonically).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("clay2008_ninf4", Path(__file__).parent.parent / "ninf4" / "model.py")
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)


def run(inputs, settings):
    Vo = inputs["Vo"]
    lo, hi = -150.0, 150.0
    f = lambda v: _n.n_inf(v, Vo) ** 4 - 0.5  # noqa: E731
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            hi = mid
        else:
            lo = mid
    return {"Vhalf": 0.5 * (lo + hi)}
