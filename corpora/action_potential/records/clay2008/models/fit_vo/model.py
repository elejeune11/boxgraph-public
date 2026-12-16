# Least-squares V_o (p. 4): unweighted sum of squared differences between n_oo^4(V_i; V_o) and the
# normalized points g_i, minimized by a bounded scalar search over [Vo_lo, Vo_hi] mV. The paper does not
# state weights; equal weights are the plain reading of "least-squares".
import importlib.util
from pathlib import Path

from scipy.optimize import minimize_scalar

_spec = importlib.util.spec_from_file_location("clay2008_ninf4", Path(__file__).parent.parent / "ninf4" / "model.py")
_n = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n)


def run(inputs, settings):
    xs, ys = inputs["g"]["x"], inputs["g"]["y"]

    def sse(Vo):
        return sum((_n.n_inf(x, Vo) ** 4 - y) ** 2 for x, y in zip(xs, ys))

    r = minimize_scalar(sse, bounds=(settings["Vo_lo"], settings["Vo_hi"]), method="bounded",
                        options={"xatol": 1e-6})
    return {"Vo": float(r.x)}
