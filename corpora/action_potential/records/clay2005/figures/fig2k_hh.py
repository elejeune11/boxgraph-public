"""Fig. 2, middle panel (p. 5): the dash-dot curve labelled n_oo^4, HH, where a dash (not a gap) covers the potential"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.45
    xa, ya = L.axes(m, [(465 * k, -80), (676 * k, -60), (891 * k, -40), (1103 * k, -20), (1521 * k, 20)],
                    [(535 * k, 1.0), (879 * k, 0.5)], (1226 * k, 1233 * k), (1298 * k, 1306 * k))
    r0 = L.tick_row(m, 1221 * k, 1150 * k, 1250 * k)
    ya = L.Axis([L.tick_row(m, 535 * k, 1298 * k, 1306 * k), L.tick_row(m, 879 * k, 1298 * k, 1306 * k), r0], [1.0, 0.5, 0.0])

    g = lambda v: (0.01 * (v + 50) / (1 - np.exp(-0.1 * (v + 50))) / (0.01 * (v + 50) / (1 - np.exp(-0.1 * (v + 50))) + 0.125 * np.exp(-(v + 60) / 80))) ** 4
    return L.curve_at(m, xa, ya, at, (640 * k, 1215 * k), near=g)
