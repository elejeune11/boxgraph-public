"""Fig. 14(C) (p. 20): the times of the action potential peaks after the first in the axon's spontaneous train at pHi 8.5, by the 50 ms bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    W = m.shape[1]
    rows = np.nonzero(m[:, int(0.45 * W):int(0.93 * W)].any(axis=1))[0]
    tipr = rows[0]
    band = m[tipr:tipr + 140, int(0.45 * W):int(0.93 * W)]
    g = [q for q in L.runs(np.nonzero(band.sum(axis=0) > 25)[0], gap=8)]
    cs = [int(0.45 * W) + (a + b) / 2 for a, b in g]
    H = m.shape[0]
    best = None
    for r in range(int(0.75 * H), H):
        for a, b in L.runs(np.nonzero(m[r, int(0.4 * W):int(0.8 * W)])[0], gap=6):
            if best is None or b - a > best[1] - best[0]:
                best = (a, b, r)
    tx = (best[1] - best[0]) / 50.0
    out = []
    for i, c in enumerate(cs[1:], 2):
        y = (c - cs[0]) / tx
        e = 6 / tx + 0.012 * y
        out.append({"x": float(i), "y": y, "lo": y - e, "hi": y + e, "px": [c, float(tipr + 60)], "note": f"50 ms bar {best}"})
    return out
