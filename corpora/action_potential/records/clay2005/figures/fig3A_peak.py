"""Fig. 3(A) (p. 6): the peak of the recorded action potential (30 uA/cm2, 1 ms), against panel C's voltage bar (panel A has none)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.4
    top, bot = L.vbar(m, 1735 * k, 200 * k, 365 * k)
    vy = L.Axis([top, bot], [0, -50])
    vy.mis = 2.0
    s = m[int(40 * k):int(130 * k), int(150 * k):int(260 * k)]
    rr = np.nonzero(s.sum(axis=1) >= 3)[0]
    r = int(40 * k) + rr[0]
    c = int(150 * k) + float(np.nonzero(s[rr[0]])[0].mean())
    return [L.point(c, r + 4, None, vy, 5 + 0.01 * (bot - r), x_as=1.0)]
