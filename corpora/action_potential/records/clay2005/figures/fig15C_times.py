"""Fig. 15(C) (p. 22): the times of the action potential peaks after the first in the model's spontaneous train at pHi 8.5, by the 20 msec bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.38
    s0, s1 = L.hbar(m, 1615 * k, 470 * k, 620 * k, w=14)
    tx = (s1 - s0) / 20.0
    tips = []
    for a, b in ((525, 553), (668, 698), (812, 842), (956, 986)):
        s = m[int(1240 * k):int(1330 * k), int(a * k):int(b * k)]
        r = np.nonzero(s.sum(axis=1) >= 2)[0][0]
        tips.append((int(a * k) + float(np.nonzero(s[r + 2])[0].mean()), int(1240 * k) + float(r)))
    out = []
    for i, (c, r) in enumerate(tips[1:], 2):
        y = (c - tips[0][0]) / tx
        e = 5 / tx + 0.012 * y
        out.append({"x": float(i), "y": y, "lo": y - e, "hi": y + e, "px": [c, r]})
    return out
