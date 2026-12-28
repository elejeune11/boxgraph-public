"""Fig. 4, lower inset (p. 8): the outline of the current during the 3 ms step as a fraction of its final value; the width of the inset's base from the foot of the vertical edge back to the left end of the line taken as the step"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.3
    top, bot = L.vbar(m, 1118 * k, 1310 * k, 1625 * k, w=20)
    c0, c1 = L.hbar(m, 1610 * k, 825 * k, 1130 * k, w=14)
    xa = L.Axis([c0, c1], [0, 3])
    ya = L.Axis([bot, top], [0, 1])
    xa.mis = ya.mis = 2.0
    out = L.curve_at(m, xa, ya, at, (1305 * k, 1606 * k), pick="top", max_run=90)
    for q in out:
        if q["x"] <= 0.3:
            r = 1608 * k
            q.update(L.point(xa.px(q["x"]), r, xa, ya, 8, x_as=q["x"]))
            q["y"] = max(0.0, q["y"])
            q["hi"] = max(q["hi"], q["y"])
    return out
