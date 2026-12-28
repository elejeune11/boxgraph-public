"""Fig. 18 (p. 26): the heights above the resting line of the two action potentials of the node model, in the order in which they peak, by the 50 mV bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    top, bot = L.vbar(m, 1321 * k, 215 * k, 630 * k)
    u = 50.0 / (bot - top)
    base = L.tick_row(m, 880 * k, 60 * k, 180 * k)
    out = []
    for i, (a, b) in enumerate(((495, 550), (690, 745)), 1):
        s = m[int(30 * k):int(200 * k), int(a * k):int(b * k)]
        r = int(np.nonzero(s.any(axis=1))[0][0])
        c = a * k + float(np.nonzero(s[r + 1])[0].mean())
        r = 30 * k + r + 5
        y = (base - r) * u
        e = 4 * u + 0.006 * y
        out.append({"x": float(i), "y": y, "lo": y - e, "hi": y + e, "px": [c, float(r)]})
    return out
