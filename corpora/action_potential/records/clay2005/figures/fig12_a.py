"""Fig. 12 (p. 19): the curve labelled a: the steady-state current the Vandenberg-Bezanilla model predicts once slow inactivation is included"""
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

    return H.along(m, xa, ya, at, H.guide([(620, 250), (680, 273), (751, 325), (830, 400), (870, 430), (900, 437), (935, 425), (1000, 370), (1055, 325), (1110, 290), (1160, 268), (1207, 254)], k), 14, max_run=40)
