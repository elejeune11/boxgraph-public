"""Fig. 3(A) (p. 6): the recorded action potential on its falling phase and after it; time from the foot of the pulse, 1 ms from the stimulus bar, voltage from panel C's 50 mV bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.4
    top, bot = L.vbar(m, 1735 * k, 200 * k, 365 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s0, s1 = L.hbar(m, 413 * k, 140 * k, 190 * k, w=12)
    tx = float(s1 - s0 + 1)
    _, _, onset = L.trace_reader(m, (80 * k, 377 * k, 15), (25 * k, 30 * k, 500 * k, 425 * k), tx, vy)
    col = {}
    for c in range(int(35 * k), int(482 * k)):
        rr = np.nonzero(m[int(40 * k):int(425 * k), c])[0]
        g = [q for q in L.runs(rr, gap=8) if q[1] - q[0] >= 3]
        g = [q for q in g if q[1] + int(40 * k) < 409 * k or c > 195 * k]
        if g:
            a, b = max(g, key=lambda q: q[1] - q[0])
            a, b = a + int(40 * k), b + int(40 * k)
            col[c] = ((a + b) / 2, (b - a + 1) / 2, a, b)
    return L.trace_at(col, onset, tx, vy, at, 2.0 / tx)
