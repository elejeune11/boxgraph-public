"""Fig. 10 (p. 16): the solid curve (said to be Eq. 10), left axis, at potentials clear of the points"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.4
    xa = L.Axis([L.tick_col(m, c * k, 154 * k, 164 * k) for c in (319, 505, 695, 884, 1074, 1263, 1454)], [-80, -60, -40, -20, 0, 20, 40])
    r0 = L.tick_row(m, 170 * k, 745 * k, 870 * k)
    ya = L.Axis([r0, L.tick_row(m, 443 * k, 134 * k, 146 * k), L.tick_row(m, 715 * k, 134 * k, 146 * k)], [0, -2, -4])

    g = lambda v: 4.3 * (v / 24) * (0.05 * np.exp(v / 24) - 0.43) / ((np.exp(v / 24) - 1) * (1 + np.exp(-(v + 65) / 7)))   # only to choose the run
    return L.curve_at(m, xa, ya, at, (174 * k, 800 * k), near=g)
