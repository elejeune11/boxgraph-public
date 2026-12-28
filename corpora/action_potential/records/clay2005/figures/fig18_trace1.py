"""Fig. 18 (p. 26): the first of the two action potentials on its falling phase, as height above the resting line; time from the start of the pulse by the 1 ms bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    top, bot = L.vbar(m, 1321 * k, 215 * k, 630 * k)
    s0, s1 = L.hbar(m, 927 * k, 180 * k, 585 * k, w=10)
    base = L.tick_row(m, 880 * k, 60 * k, 180 * k)
    tx = float(s1 - s0)
    vy = L.Axis([base, base - (bot - top)], [0, 50])
    vy.mis = 1.5
    xa = L.Axis([s0, s1], [0, 1])
    xa.mis = 3.0
    g = {0.25: 15, 0.45: 23, 1.0: 100, 1.2: 84, 1.4: 66, 1.6: 48, 1.75: 31, 1.9: 12.5}
    return L.curve_at(m, xa, vy, at, (40 * k, 876 * k), near=lambda t: g[round(t, 2)])
