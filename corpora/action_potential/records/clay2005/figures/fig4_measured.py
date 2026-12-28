"""Fig. 4, bottom panel (p. 8): the filled circles: K+ concentration in the space at the end of each 3 ms step, from the measured currents, against the charge moved (the origin left out)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.3
    xa = L.Axis([L.tick_col(m, c * k, 1723 * k, 1730 * k) for c in (298, 496, 689, 879, 1071)], [1, 2, 3, 4, 5])
    ya = L.Axis([L.tick_row(m, r * k, 91 * k, 98 * k) for r in (957, 1150, 1340, 1531)] + [L.tick_row(m, 1720 * k, 900 * k, 1040 * k)], [40, 30, 20, 10, 0])
    bl, op = L.blobs(m, 17, box=(140 * k, 840 * k, 1160 * k, 1745 * k), min_area=1500)
    bl = [b for b in bl if 45 < b[2] < 85 and b[3] < 110]

    return [L.point(c, r, xa, ya, 5) for c, r, w, h, a in bl]
