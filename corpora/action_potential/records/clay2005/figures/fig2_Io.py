"""Fig. 2, upper inset (p. 5): the lengths of the three arrows I_o (end-of-step current) at V = -30, -10 and 10 mV, scaled by the 1 mA/cm2 bar"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.45
    top, bot = L.vbar(m, 777 * k, 575 * k, 760 * k)
    u = bot - top
    out = []
    for v, c, a, b in ((-30, 808, 495, 578), (-10, 805, 296, 475), (10, 779, 70, 366)):
        t, d = L.vbar(m, c * k, a * k, b * k, w=16)
        y = (d - t) / u
        e = (5 + y * 4) / u
        out.append({"x": v, "y": y, "lo": y - e, "hi": y + e, "px": [c * k, float(t)], "px_lo": float(t), "px_hi": float(d)})
    return out
