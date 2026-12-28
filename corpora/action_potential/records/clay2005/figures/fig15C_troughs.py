"""Fig. 15(C) (p. 22): the most negative potential after each of the first three action potentials of the model's spontaneous train at pHi 8.5"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 3150 / 2576
    top, bot = L.vbar(m, 2258 * k, 455 * k, 755 * k)
    vy = H.scale_from(top, bot, 0.0, -50.0, mis=2.5)
    tips = H.spike_tips(m, 190 * k, 350 * k, 1100 * k, 2230 * k, gap=20)

    res = []
    for i, (c, r) in enumerate(tips[:3], 1):
        a, b = H.tip(m, c + 40, c + 220, 700 * k, 870 * k, thick=9, sign=1)
        res.append(L.point(a, b, None, vy, 5, x_as=float(i)))
    return res
