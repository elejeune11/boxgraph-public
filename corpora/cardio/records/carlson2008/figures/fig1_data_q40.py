"""This reading: the tri_down symbols.
Fig. 1 (p. 4): the experimental points (Ref. 33) of one symbol shape, at the printed
pressures 20..120 mmHg. Lines are removed by a morphological opening (a disk wider than
the line); each remaining blob is classified by its shape. Blobs where several symbols
overlap are left unread."""
import math

import numpy as np
from scipy import ndimage

from boxgraph import digitize as D

WHICH = "tri_down"
X_LABELS = [20.0, 40.0, 60.0, 80.0, 100.0, 120.0]
Y_LABELS = [20.0 * i for i in range(1, 10)]


def _groups(idx):
    out, cur = [], []
    for i in list(idx) + [None]:
        if cur and (i is None or i != cur[-1] + 1):
            out.append((cur[0] + cur[-1]) / 2 + 0.5)
            cur = []
        if i is not None:
            cur.append(i)
    return out


def _calibrate(image):
    gray = image.astype(float).mean(axis=2)
    d = gray < D.dark_threshold(gray)
    H, W = d.shape
    rowfrac, colfrac = d.mean(axis=1), d.mean(axis=0)
    xs_rows = [r for r in range(H // 2, H) if rowfrac[r] > 0.5]
    top_rows = [r for r in range(0, H // 2) if rowfrac[r] > 0.5]
    ys_cols = [c for c in range(0, W // 2) if colfrac[c] > 0.5]
    right_cols = [c for c in range(W // 2, W) if colfrac[c] > 0.5]
    rs0, cs1 = min(xs_rows), max(ys_cols)
    band = d[rs0 - 30:rs0 - 6, :]
    xt = _groups([c for c in range(cs1 + 20, W) if band[:, c].all()])
    band = d[:, cs1 + 6:cs1 + 30]
    yt = sorted(_groups([r for r in range(0, rs0 - 20) if band[r, :].all()]), reverse=True)
    if len(xt) < len(X_LABELS) or len(yt) != len(Y_LABELS):
        raise D.CalibrationError(f"ticks found: x {len(xt)}, y {len(yt)}")
    xa = D.Axis("linear", list(zip(xt[:len(X_LABELS)], X_LABELS)))
    ya = D.Axis("linear", list(zip(yt, Y_LABELS)))
    inner = np.zeros_like(d)
    r_top = max(top_rows) + 40 if top_rows else 40
    c_right = min(right_cols) - 40 if right_cols else W - 40
    inner[r_top:rs0 - 40, cs1 + 40:c_right] = d[r_top:rs0 - 40, cs1 + 40:c_right]
    return xa, ya, inner


def _shape(blob):
    rows, cols = np.nonzero(blob)
    h, w = rows.max() - rows.min() + 1, cols.max() - cols.min() + 1
    fill = len(rows) / float(h * w)
    sub = blob[rows.min():rows.max() + 1, cols.min():cols.max() + 1]
    width = sub.sum(axis=1).astype(float)
    w20, w50, w80 = (width[int(f * (h - 1))] / w for f in (0.2, 0.5, 0.8))
    if min(w20, w50, w80) > 0.92:
        return "square"
    if fill > 0.7:
        return "circle"
    if w20 < 0.6 and w80 < 0.6 and w50 > 0.85:
        return "diamond"
    if w20 < w80 - 0.25:
        return "tri_up"
    if w80 < w20 - 0.25:
        return "tri_down"
    return "unknown"


def read(image, at):
    xa, ya, m = _calibrate(image)
    r = 13
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    opened = ndimage.binary_opening(m, structure=(xx * xx + yy * yy) <= r * r)
    lab, n = ndimage.label(opened)
    objs = ndimage.find_objects(lab)
    sizes = [(s[0].stop - s[0].start, s[1].stop - s[1].start) for s in objs]
    single = float(np.median([max(h, w) for h, w in sizes])) if sizes else 0.0
    upp = abs(ya.b)
    mis = max(xa.residual_px, ya.residual_px, 0.5)
    out = []
    for xv in X_LABELS:
        pc = xa.to_pixel(xv)
        found, crowded = [], False
        for i, s in enumerate(objs):
            cc = (s[1].start + s[1].stop) / 2
            if abs(cc - pc) > single:
                continue
            h, w = sizes[i]
            if max(h, w) < 0.6 * single:  # an arrowhead, not a symbol
                continue
            if max(h, w) > 1.35 * single:
                crowded = True
                continue
            kind = _shape(lab[s] == i + 1)
            if kind == WHICH:
                found.append(((s[0].start + s[0].stop) / 2, s, h))
        if len(found) != 1:
            # overlapping symbols (at 20 and 40 mmHg, and 120 mmHg for the active flows) are
            # not read: the point is left out rather than guessed
            continue
        row, s, h = found[0]
        # the opening trims sharp corners by up to the disk radius: widen by that
        y = ya.to_value(row)
        e = (r + mis + 2) * upp
        out.append({"x": xv, "y": y, "lo": y - e, "hi": y + e, "px": [(s[1].start + s[1].stop) / 2, row],
                    "note": f"{WHICH} symbol, centre of its box"})
    return out
