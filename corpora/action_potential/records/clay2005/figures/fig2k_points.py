"""Fig. 2, middle panel (p. 5): the filled circles (I_o normalized by the GHK equation) with their error bars; the four touching circles between about -62 and -56 mV are left out"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.45
    xa, ya = L.axes(m, [(465 * k, -80), (676 * k, -60), (891 * k, -40), (1103 * k, -20), (1521 * k, 20)],
                    [(535 * k, 1.0), (879 * k, 0.5)], (1226 * k, 1233 * k), (1298 * k, 1306 * k))
    r0 = L.tick_row(m, 1221 * k, 1150 * k, 1250 * k)
    ya = L.Axis([L.tick_row(m, 535 * k, 1298 * k, 1306 * k), L.tick_row(m, 879 * k, 1298 * k, 1306 * k), r0], [1.0, 0.5, 0.0])

    bl, op = L.blobs(m, 17, box=(550 * k, 500 * k, 1645 * k, 1240 * k), min_area=700)
    out = []
    for c, r, w, h, a in bl:
        if w > 75 or h > 75 or w < 30 or (xa.val(c) > 5 and ya.val(r) < 0.8):
            continue
        out.append(L.with_bar(L.point(c, r, xa, ya, 3.5), m, c, r, 22, ya) if abs(xa.val(c)) > 3 and -51 < xa.val(c) < 12
                   else L.point(c, r, xa, ya, 3.5))
    return out
