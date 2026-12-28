"""Fig. 2, upper inset (p. 5): the K+ current record for the step to -10 mV; zero time at the left end of the line marked V, 5 ms and 1 mA/cm2 from the bars"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.45
    top, bot = L.vbar(m, 777 * k, 575 * k, 760 * k)
    c0, c1 = L.hbar(m, 750 * k, 610 * k, 785 * k, w=20)
    s0, s1 = L.hbar(m, 659 * k, 95 * k, 690 * k, w=20)
    col, base, _ = L.trace_reader(m, (70 * k, 466 * k, 15), (25 * k, 40 * k, 672 * k, 580 * k), None, None, onset=0)
    vy = L.Axis([base, base - (bot - top)], [0, 1])
    vy.mis = 2.0
    return L.trace_at(col, s0, (c1 - c0) / 5.0, vy, at, 4.0 / (c1 - c0))
