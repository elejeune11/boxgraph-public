"""Fig. 12 (p. 19): the solid curve through the points (Eq. 10, as in Fig. 10), at potentials clear of the points"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 3140 / 2576
    # the tick labelled -20 stands 2 mV from its place among the evenly spaced others and is left out of the fit
    xa = L.Axis([L.tick_col(m, c * k, 212 * k, 228 * k) for c in (137, 444, 751, 1055)] + [L.tick_col(m, c * k, 200 * k, 218 * k) for c in (1985, 2280)], [-100, -80, -60, -40, 20, 40])
    r = [L.tick_row(m, 672 * k, 1684 * k, 1700 * k), L.tick_row(m, 1115 * k, 1684 * k, 1706 * k)]
    ra, rb = L.tick_row(m, 239 * k, 190 * k, 260 * k), L.tick_row(m, 227 * k, 2300 * k, 2420 * k)
    sl = (rb - ra) / ((2360 - 225) * k)
    c0 = 1690 * k
    ya = L.Axis([ra + sl * (c0 - 225 * k), *r], [0, -2, -4])
    ya.slope, ya.c0 = sl, c0

    return H.along(m, xa, ya, at, H.guide([(137, 253), (220, 265), (297, 288), (380, 335), (444, 395), (505, 465), (560, 560), (605, 660), (680, 815), (751, 963), (790, 1020), (830, 1063), (905, 1094), (985, 1076), (1060, 1036), (1207, 928), (1366, 805), (1512, 692), (1670, 593), (1815, 505), (1985, 418), (2130, 349), (2280, 288), (2400, 245)], k), 20, max_run=50)
