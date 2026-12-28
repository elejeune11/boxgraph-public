"""Fig. 1, inset (p. 4): the K+ current record during the 30 ms step to -30 mV; time from the inset's axis (0 at its left end)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    xa = L.Axis([L.tick_col(m, c * k, 628 * k, 634 * k) for c in (234, 430, 626)], [10, 20, 30])
    ya = L.Axis([L.tick_row(m, 346 * k, 43 * k, 50 * k), L.tick_row(m, 557 * k, 50 * k, 72 * k)], [2, 0])
    return L.curve_at(m, xa, ya, at, (470 * k, 553 * k))
