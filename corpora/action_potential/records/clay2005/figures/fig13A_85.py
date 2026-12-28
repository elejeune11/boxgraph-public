"""Fig. 13(A) (p. 19): the voltage response to the hyperpolarizing current step at pHi = 8.5; time from the start of the step by the 10 ms arrow; the potential from the two levels printed at the ends of the record, -59 and -93 mV"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    a0 = min(np.nonzero(m[300:350, 340:500].any(axis=0))[0]) + 340
    a1 = max(np.nonzero(m[300:340, 1300:1430].any(axis=0))[0]) + 1300
    # the scan is tilted: the line of the current step, which is flat, gives the tilt
    ra, rb = H.run_at(m, 400, 240, 10, 30)[0], H.run_at(m, 1380, 228, 10, 30)[0]
    sl = (rb - ra) / 980.0
    g = H.guide([(378, 1136), (410, 1175), (460, 1217), (520, 1250), (600, 1280), (700, 1307), (850, 1337), (1000, 1360), (1150, 1376), (1300, 1385), (1432, 1391)])
    q0 = np.median([H.run_at(m, c, 1136, 12, 30)[0] - sl * (c - 300) for c in range(275, 345, 5)])
    q1 = np.median([H.run_at(m, c, g(c), 10, 30)[0] - sl * (c - 300) for c in range(1433 - 40, 1433 - 5, 5)])
    ya = H.scale_from(q0, q1, -59, -93, mis=4)       # the levels are printed to 1 mV: about 4 pixels either way
    ya.slope, ya.c0 = sl, 300
    xt = H.scale_from(376, 376 + (a1 - a0), 0.0, 10.0, mis=6)
    return H.along(m, xt, ya, at, g, 14, max_run=40)
