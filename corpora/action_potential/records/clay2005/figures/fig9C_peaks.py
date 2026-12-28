"""Fig. 9(C) (p. 15): the peak potentials of the six action potentials, in order"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    top, bot = L.vbar(m, 1091 * k, 1265 * k, 1480 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s0, s1 = L.hbar(m, 1587 * k, 300 * k, 645 * k, w=10)
    tx = (s1 - s0) / 20.0              # the horizontal bar is printed as 20 ms
    m[int(1587 * k) - 8:int(1587 * k) + 9, s0 - 5:s1 + 6] = False
    col, base, onset = L.trace_reader(m, (80 * k, 1506 * k, 15), (40 * k, 1085 * k, 1089 * k, 1585 * k), tx, vy)

    out = []
    for i, g in enumerate([(125, 145), (265, 290), (400, 425), (535, 560), (670, 697), (805, 832)], 1):
        c, r = L.peak_row(col, g[0] * k, g[1] * k)
        out.append(L.point(c, r + 3, None, vy, 5 + 0.01 * (bot - r), x_as=float(i)))
    return out
