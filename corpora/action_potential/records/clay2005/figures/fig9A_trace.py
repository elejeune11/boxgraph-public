"""Fig. 9(A) (p. 15): the simulated response to the long pulse with the Vandenberg-Bezanilla I_Na, away from the upstroke; time from the foot of the pulse by the 20 ms bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    top, bot = L.vbar(m, 1094 * k, 190 * k, 405 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s0, s1 = L.hbar(m, 477 * k, 300 * k, 645 * k, w=10)
    tx = (s1 - s0) / 20.0              # the horizontal bar is printed as 20 ms
    m[int(477 * k) - 8:int(477 * k) + 9, s0 - 5:s1 + 6] = False
    col, base, onset = L.trace_reader(m, (80 * k, 435 * k, 15), (40 * k, 25 * k, 1092 * k, 495 * k), tx, vy)
    return L.trace_at(col, onset, tx, vy, at, 2.0 / (s1 - s0))
