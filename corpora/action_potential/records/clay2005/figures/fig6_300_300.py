"""Fig. 6 (p. 10): the filled circles: 300 mM K+ inside and outside, where they are not covered by a square, with the error bars that show"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.45
    xa = L.Axis([L.tick_col(m, c * k, 664 * k, 676 * k) for c in (207, 424, 639, 1067, 1285)], [-150, -100, -50, 50, 100])
    ya = L.Axis([L.tick_row(m, r * k, 830 * k, 846 * k) for r in (250, 466, 899, 1115, 1330, 1547)], [4, 2, -2, -4, -6, -8])

    bl, _ = L.blobs(m, 20, box=(150 * k, 60 * k, 1330 * k, 1680 * k), min_area=1300)
    bl = [b for b in bl if 40 < b[2] < 90 and b[3] < 100 and not (b[0] < 520 * k and b[1] < 330 * k)]
    sq = [b for b in bl if ya.val(b[1]) > 0.0537 * xa.val(b[0]) + (0.35 if xa.val(b[0]) < 50 else -0.6)]
    ci = [b for b in bl if b not in sq]

    out = []
    for c, r, w, h, a in ci:
        p = L.point(c, r, xa, ya, 5)
        out.append(L.with_bar(p, m, c, r, 27, ya) if -130 < xa.val(c) < -70 else p)
    return out
