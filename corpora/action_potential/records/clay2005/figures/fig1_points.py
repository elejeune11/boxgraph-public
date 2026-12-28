"""Fig. 1 (p. 4): the eight filled circles: K+ current just after the second step, against its potential (not the inset, not the curve)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    xa, ya = L.axes(m, [(279 * k, -125), (450 * k, -100), (626 * k, -75), (797 * k, -50), (973 * k, -25), (1317 * k, 25)],
                    [(428 * k, 3), (590 * k, 2), (753 * k, 1), (1079 * k, -1)], (899 * k, 909 * k), (1147 * k, 1157 * k))

    bl, _ = L.blobs(m, 9, box=(200 * k, 330 * k, 1480 * k, 1070 * k), min_area=1200)
    return [L.point(c, r, xa, ya, 3) for c, r, w, h, a in bl if 40 < w < 75 and 40 < h < 75]
