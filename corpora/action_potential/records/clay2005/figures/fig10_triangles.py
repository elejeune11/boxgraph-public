"""Fig. 10 (p. 16): the filled triangles (the other set of I_NaP measurements), left axis, read at the centre of their ink; triangles mostly hidden by a square left out"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.4
    xa = L.Axis([L.tick_col(m, c * k, 154 * k, 164 * k) for c in (319, 505, 695, 884, 1074, 1263, 1454)], [-80, -60, -40, -20, 0, 20, 40])
    r0 = L.tick_row(m, 170 * k, 745 * k, 870 * k)
    ya = L.Axis([r0, L.tick_row(m, 443 * k, 134 * k, 146 * k), L.tick_row(m, 715 * k, 134 * k, 146 * k)], [0, -2, -4])

    bx = (100 * k, 176 * k, 1240 * k, 960 * k)
    sq, op = L.blobs(m, 20, box=bx, min_area=1500)          # a square holds this disc, a triangle of this size does not
    rest = m & ~L.ndimage.binary_dilation(op, iterations=7)
    tr, _ = L.blobs(rest, 10, box=bx, min_area=500)
    keep = lambda c, r: not ((300 * k < c < 440 * k and 580 * k < r) or (900 * k < c and 700 * k < r) or (abs(r - 465 * k) < 22 * k and (c < 370 * k or c > 1150 * k)))
    sq = [b for b in sq if keep(b[0], b[1]) and b[2] < 75]
    tr = [b for b in tr if keep(b[0], b[1]) and 30 < b[2] < 75]
    def bar(p, c, r, half, others):
        # the bar's ends; where a mark of the other set shares the potential, only the end away from it, mirrored
        mate = [q for q in others if abs(q[0] - c) < 14]
        p = L.with_bar(p, m, c, r, half, ya)
        if mate:
            y, e = p["y"], (2 + ya.mis) * abs(ya.k)
            d = (p["bar_hi"] - y) if mate[0][1] > r else (y - p["bar_lo"])
            d = max(d, half * abs(ya.k))
            p.update(bar_lo=y - d, bar_hi=y + d, bar_lo_outer=y - d - e, bar_hi_outer=y + d + e,
                     note="shares its potential with a mark of the other set: the free end of the bar, mirrored")
        return p

    full = float(np.median([b[4] for b in tr]))
    return [bar(L.point(c, r, xa, ya, 9), c, r, 30, sq) for c, r, w, h, a in tr if a > 0.75 * full and w > 40]
