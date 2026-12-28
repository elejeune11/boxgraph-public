"""Fig. 16(C) (p. 23): the FitzHugh-Nagumo model's responses to the 20 pulses: the highest point in the first 0.9 of the interval after each pulse, above the resting line before the first, as a fraction of that after the first pulse (the voltage bars have no printed value)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 4060 / 2016
    tr = L.component(m, (int(58 * k), int(1653 * k), 12), tuple(int(v * k) for v in (45, 1325, 1730, 1750)))
    col = {}
    for c in np.nonzero(tr.any(axis=0))[0]:
        rr = np.nonzero(tr[:, c])[0]
        col[int(c)] = ((rr[0] + rr[-1]) / 2, 0, int(rr[0]), int(rr[-1]))
    rest = float(np.median([col[c][0] for c in range(int(53 * k), int(66 * k)) if c in col]))
    mk = [a for a, b in H.marks_row(m, 1774 * k, 20 * k, 1760 * k, w=16)]
    period = float(np.median(np.diff(mk)))
    last = mk[-1]
    starts = [last - period * i for i in range(20)][::-1]      # the marks are evenly spaced; the last 20 are the pulses
    h = H.train_heights(m, col, starts, period, rest, 4)
    h0 = h[0][1]
    return [H.value(i, y / h0, 5 / h0, (c, rest - y)) for i, (c, y) in enumerate(h, 1)]
