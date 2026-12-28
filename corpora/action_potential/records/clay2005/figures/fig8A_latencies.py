"""Fig. 8(A) (p. 14): the times of the three peaks from the foot of the pulse, by the 5 ms bar, in order"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    m[:, 1580:] &= False
    m0 = L.ink(image)
    top, bot = L.vbar(m0, 1612, 280, 700)
    ya = H.scale_from(top, bot, 0.0, -50.0, mis=3)
    b0, b1 = L.hbar(m0, 931, 280, 960, w=16)
    rest = np.median([H.run_at(m, c, 752, 14, 50)[0] for c in range(240, 295, 5)])
    on = next(c for c in range(290, 400) if all(H.run_at(m, c + i, rest, 90, 60)[0] < rest - 5 for i in range(6)))
    xt = H.scale_from(on, on + (b1 - b0), 0.0, 5.0, mis=6)

    res = []
    for i, (c, r) in enumerate(((630, 92), (752, 177), (825, 242)), 1):
        a, b = H.tip(m, c - 14, c + 14, r - 30, r + 25)
        res.append(H.value(i, xt.val(a), 8 * xt.k, (a, b)))
    return res
