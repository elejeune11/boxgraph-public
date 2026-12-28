"""Fig. 12 (p. 19): the open triangles: the triangles of Fig. 10 between -60 and -40 mV less curve a, read at the centre of their white inside (the filled triangles are those of Fig. 10 unchanged and are not read again)"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib2", Path(__file__).with_name("_lib2.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
L = H.L


def read(image, at):
    m = L.ink(image)
    k = 3140 / 2576
    # the tick labelled -20 stands 2 mV from its place among the evenly spaced others and is left out of the fit
    xa = L.Axis([L.tick_col(m, c * k, 212 * k, 228 * k) for c in (137, 444, 751, 1055)] + [L.tick_col(m, c * k, 200 * k, 218 * k) for c in (1985, 2280)], [-100, -80, -60, -40, 20, 40])
    r = [L.tick_row(m, 672 * k, 1684 * k, 1700 * k), L.tick_row(m, 1115 * k, 1684 * k, 1706 * k)]
    ra, rb = L.tick_row(m, 239 * k, 190 * k, 260 * k), L.tick_row(m, 227 * k, 2300 * k, 2420 * k)
    sl = (rb - ra) / ((2360 - 225) * k)
    c0 = 1690 * k
    ya = L.Axis([ra + sl * (c0 - 225 * k), *r], [0, -2, -4])
    ya.slope, ya.c0 = sl, c0

    s = L.ndimage.binary_fill_holes(m) & ~m
    def mark(c, r):
        """Centre of the white inside of an open mark, as the middle of what its pieces span, and its size."""
        c, r = int(c * k), int(r * k)
        w = 24
        b = s[r - w:r + w, c - w:c + w]
        lab, n = L.ndimage.label(b)
        keep = [i for i in range(1, n + 1) if (lab == i).sum() > 20 and not (np.nonzero((lab == i).any(axis=1))[0][0] == 0 or np.nonzero((lab == i).any(axis=0))[0][0] == 0
                or np.nonzero((lab == i).any(axis=1))[0][-1] == 2 * w - 1 or np.nonzero((lab == i).any(axis=0))[0][-1] == 2 * w - 1)]
        rr, cc = np.nonzero(np.isin(lab, keep))
        return c - w + cc, r - w + rr
    def bar(p, c, y, half, side):
        """Bar ends: both sides if side is 0, else only the end away from the other mark at this potential, mirrored."""
        up = y - L.stem(m, c, y - half, -1, half=3, gap=8)
        dn = L.stem(m, c, y + half, +1, half=3, gap=8) - y
        if side:
            d = up if side < 0 else dn
            up = dn = d
            p["note"] = "shares its potential with a mark of the other set: the free end of the bar, mirrored"
        u = abs(ya.k)
        e = (3 + ya.mis) * u
        p.update(bar_lo=p["y"] - dn * u, bar_hi=p["y"] + up * u, bar_lo_outer=p["y"] - dn * u - e, bar_hi_outer=p["y"] + up * u + e)
        if max(up, dn) < half + 6:
            p["note"] = "error bar hidden inside the marker: at most the marker"
        return p

    res = []
    for c, r, side in ((756, 912, -1), (830, 754, 0), (906, 1188, 1), (1057, 1112, 1)):
        cc, rr = mark(c, r)
        x, y = float(cc.mean()), float(rr.mean())
        res.append(bar(L.point(x, y, xa, ya, 7), x, y, 24, side))
    return res
