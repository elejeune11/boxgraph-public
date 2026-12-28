"""Fig. 2, bottom panel (p. 5): the filled circles (Na+ conductance activation with inactivation removed, Oxford 1981) with their error bars"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.5
    xa, _ = L.axes(m, [(113 * k, -80), (347 * k, -60), (582 * k, -40), (816 * k, -20), (1287 * k, 20)],
                   [(437 * k, 0.5)], (804 * k, 814 * k), (1054 * k, 1064 * k))
    ya = L.Axis([L.tick_row(m, 52 * k, 1054 * k, 1064 * k), L.tick_row(m, 437 * k, 1054 * k, 1064 * k),
                 L.tick_row(m, 822 * k, 1100 * k, 1250 * k)], [1.0, 0.5, 0.0])

    bl, op = L.blobs(m, 19, box=(400 * k, 25 * k, 1260 * k, 840 * k), min_area=1200)
    bl = [b for b in bl if not (xa.val(b[0]) > 6 and ya.val(b[1]) < 0.8)]
    out = []
    for c, r, w, h, a in bl:
        if 40 < w < 70:
            if h < 75:
                q = [r]
            else:                       # two circles that touch: one a radius below the top, one a radius above the foot
                q = [r - h / 2 + w / 2, r + h / 2 - w / 2]
            v = xa.val(c)
            for y in q:
                p = L.point(c, y, xa, ya, 4)
                if -46 < v < 8 and abs(v) > 2:
                    p = L.with_bar(p, m, c, y, 27, ya)
                out.append(p)
    return out
