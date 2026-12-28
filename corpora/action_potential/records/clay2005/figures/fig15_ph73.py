"""Fig. 15(A) (p. 22): the curve labelled pHi = 7.3: the model's steady-state current-voltage relation"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.38
    xa = L.Axis([L.tick_col(m, c, r0, r1, w=22) for c, r0, r1 in ((165, 557, 568), (815, 552, 563), (1455, 547, 559), (2104, 543, 555))], [-90, -80, -70, -60])
    ya = L.Axis([L.tick_row(m, r * k, 1048 * k, 1053 * k, w=22) for r in (52, 377, 540, 698)], [5, -5, -10, -15])
    ya.tilt(m, (1000, 572), (2600, 563), 2749)

    g = {-88: -11.8, -85: -10.9, -80: -9.4, -75: -8.4, -70: -7.4, -65: -6.5, -62: -5.7, -60: -4.8, -57: -2.4, -54: 3}
    return L.curve_at(m, xa, ya, at, (45 * k, 640 * k), near=lambda v: g[int(v)])
