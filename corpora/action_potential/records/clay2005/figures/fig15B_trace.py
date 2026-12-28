"""Fig. 15(B) (p. 22): the model's response to the brief pulse at pHi 7.3, away from the upstroke; time from the foot of the pulse by the 20 msec bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    top, bot = L.vbar(m, 592, 260, 620)
    vy = H.scale_from(top, bot, 0.0, -50.0, mis=2.5)
    b0, b1 = L.hbar(m, 858, 1220, 1600, w=14)
    tx = (b1 - b0) / 20.0

    col, base, on = L.trace_reader(m, (95, 656, 14), (50, 20, 1760, 750), tx, vy, onset=None)
    return L.trace_at(col, on, tx, vy, at, 0.015)
