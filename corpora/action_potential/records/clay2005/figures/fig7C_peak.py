"""Fig. 7(C) (p. 11): the peak of the simulated action potential with I_K gating by n^25 (30 uA/cm2 pulse)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.42
    top, bot = L.vbar(m, 1373 * k, 165 * k, 315 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s0, s1 = L.hbar(m, 355 * k, 1090 * k, 1133 * k, w=12)
    tx = float(s1 - s0 + 1)            # the bar below the record is the 1 ms pulse
    m[:, int(1373 * k) - 14:int(1373 * k) + 15] = False
    col, base, onset = L.trace_reader(m, (1050 * k, 328 * k, 15), (1000 * k, 25 * k, 1380 * k, 350 * k), tx, vy)
    c, r = L.peak_row(col)
    return [L.point(c, r + 4, None, vy, 5 + 0.01 * (bot - r), x_as=1.0)]
