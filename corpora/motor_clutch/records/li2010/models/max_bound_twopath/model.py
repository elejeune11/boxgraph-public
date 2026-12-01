# The largest bound fraction over v0 (two-pathway catch bond): a geometric scan of v0, then a
# golden-section search in log v0 between the neighbours of the best scan point.
import importlib.util
import math
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "li2010_traction_twopath", os.path.join(_HERE, "..", "traction_twopath", "model.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)


def run(inputs, settings):
    base = dict(inputs, rho_r=1.0)
    sim = {"dx": settings["dx"], "x_max": settings["x_max"]}

    def b(lv):
        return T.run({**base, "v0": 10.0 ** lv}, sim)["bound"]

    lv = np.linspace(math.log10(settings["v_min"]), math.log10(settings["v_max"]), int(settings["n_v"]))
    vals = [b(v) for v in lv]
    k = int(np.argmax(vals))
    a, c = lv[max(k - 1, 0)], lv[min(k + 1, len(lv) - 1)]
    g = (math.sqrt(5) - 1) / 2
    p, q = c - g * (c - a), a + g * (c - a)
    bp, bq = b(p), b(q)
    for _ in range(25):
        if bp > bq:
            c, q, bq = q, p, bp
            p = c - g * (c - a)
            bp = b(p)
        else:
            a, p, bp = p, q, bq
            q = a + g * (c - a)
            bq = b(q)
    return {"bound_max": 100.0 * max(bp, bq, vals[k])}
