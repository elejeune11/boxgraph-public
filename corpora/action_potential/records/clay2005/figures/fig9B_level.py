"""Fig. 9(B) (p. 15): the steady level late in the long pulse with the HH I_Na, g'_Na = 65 mS/cm2 (level near the right end of the pulse, indexed by the maximal Na+ conductance)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    top, bot = L.vbar(m, 1091 * k, 725 * k, 940 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s0, s1 = L.hbar(m, 1009 * k, 300 * k, 645 * k, w=10)
    tx = (s1 - s0) / 20.0              # the horizontal bar is printed as 20 ms
    m[int(1009 * k) - 8:int(1009 * k) + 9, s0 - 5:s1 + 6] = False
    col, base, onset = L.trace_reader(m, (80 * k, 968 * k, 15), (40 * k, 580 * k, 1089 * k, 1020 * k), tx, vy)
    c = int(790 * k)
    y = float(np.median([col[j][0] for j in range(c - 40, c + 40)]))
    return [L.point(c, y, None, vy, 4, x_as=65.0)]
