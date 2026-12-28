"""Fig. 14(A) (p. 20): the recorded action potential and what follows it, at pHi 7.3; time from the foot of the 1 ms pulse by the 5 ms bar, 0 mV at the top of the 50 mV bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 2230 / 2010
    top, bot = L.vbar(m, 1893 * k, 325 * k, 680 * k)
    vy = H.scale_from(top, bot, 0.0, -50.0, mis=2.5)
    b0, b1 = L.hbar(m, 759 * k, 1270 * k, 1535 * k, w=14)
    tx = (b1 - b0) / 5.0

    col, base, on = L.trace_reader(m, (90 * k, 665 * k, 14), tuple(v * k for v in (30, 20, 1880, 740)), tx, vy)
    return L.trace_at(col, on, tx, vy, at, 0.01)
