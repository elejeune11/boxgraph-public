"""Fig. 14(C) (p. 20): the most negative potential after each action potential of the axon's spontaneous train at pHi 8.5, in order"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    top, bot = L.vbar(m, 2180, 360, 745)
    vy = H.scale_from(top, bot, 0.0, -50.0, mis=2.5)
    tips = H.spike_tips(m, 60, 400, 960, 2060)

    res = []
    for i, (c, r) in enumerate(tips, 1):
        a, b = H.tip(m, c + 4, c + 60, 700, 850, thick=8, sign=1)
        res.append(L.point(a, b, None, vy, 5, x_as=float(i)))
    return res
