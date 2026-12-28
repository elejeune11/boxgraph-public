"""Fig. 11, bottom panel (p. 18): the filled squares labelled true steady-state inactivation: the membrane held at each level for 5 min"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.35
    xa = L.Axis([L.tick_col(m, c, r0, r1) for c, r0, r1 in ((949, 4684, 4694), (1487, 4687, 4697), (2538, 4698, 4707))], [-80, -60, -20])
    ya = L.Axis([L.tick_row(m, 1256 * k, 134 * k, 140 * k, w=22), L.tick_row(m, 4671, 393, 406, w=22)], [1.0, 0.0])
    ya.tilt(m, (700, 4673), (2300, 4683), 410)
    bl, _ = L.blobs(m, 13, box=(200 * k, 1240 * k, 1010 * k, 1660 * k), min_area=600)
    full = float(np.median([b[4] for b in bl]))
    bl = [b for b in bl if b[4] > 0.7 * full and xa.val(b[0]) > -75]
    def square(b):
        '''Two marks at one potential: the lower is the square (its curve, labelled at the left, runs below the other).
        A mark alone at its potential: by how much of its box is inked, 0.79 for a disc and above 0.9 for a square.'''
        mate = [q for q in bl if q is not b and abs(q[0] - b[0]) < 1.5 / abs(xa.k)]
        return b[1] > mate[0][1] if mate else b[4] / min(b[2], b[3]) ** 2 >= 0.86

    return [L.point(b[0], b[1], xa, ya, 5) for b in bl if square(b)]
