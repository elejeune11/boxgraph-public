"""Fig. 4, bottom panel (p. 8): the open circles: the level predicted with the uptake term, where the circle is not wholly behind the filled one"""
import importlib.util
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("clay2005_figlib", Path(__file__).with_name("_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def read(image, at):
    m = L.ink(image)
    k = 1 / 0.3
    xa = L.Axis([L.tick_col(m, c * k, 1723 * k, 1730 * k) for c in (298, 496, 689, 879, 1071)], [1, 2, 3, 4, 5])
    ya = L.Axis([L.tick_row(m, r * k, 91 * k, 98 * k) for r in (957, 1150, 1340, 1531)] + [L.tick_row(m, 1720 * k, 900 * k, 1040 * k)], [40, 30, 20, 10, 0])
    bl, op = L.blobs(m, 17, box=(140 * k, 840 * k, 1160 * k, 1745 * k), min_area=1500)
    bl = [b for b in bl if 45 < b[2] < 85 and b[3] < 110]

    R = float(np.median([(w + h) / 4 for c, r, w, h, a in bl if h < 75]))
    hid = L.ndimage.binary_dilation(op, iterations=5)
    th = np.linspace(0, 2 * np.pi, 181)[:-1]
    out = []
    for c, r, w, h, a in bl:
        best = None
        for dy in np.arange(-1.9 * R, 1.9 * R, 1.0):
            if abs(dy) < 5:
                continue
            for dx in (-4, -2, 0, 2, 4):
                cc = np.round(c + dx + (R - 4) * np.cos(th)).astype(int)
                rr = np.round(r + dy + (R - 4) * np.sin(th)).astype(int)
                see = ~hid[rr, cc]
                if see.sum() < 40:
                    continue
                inside = np.round(r + dy + 0.45 * R * np.sin(th)).astype(int), np.round(c + dx + 0.45 * R * np.cos(th)).astype(int)
                sc = m[rr, cc][see].mean() - 0.5 * m[inside][~hid[inside]].mean() if (~hid[inside]).any() else m[rr, cc][see].mean()
                if best is None or sc > best[0]:
                    best = (sc, dy, dx, int(see.sum()))
        if best is None or best[0] < 0.55:
            continue
        out.append(L.point(c + best[2], r + best[1], xa, ya, 9, x_as=xa.val(c), note=f"ring score {best[0]:.2f} over {best[3]} visible of 180"))
    return out
