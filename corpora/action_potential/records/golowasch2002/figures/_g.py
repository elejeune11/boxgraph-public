"""Shared calibration helpers for the golowasch2002 figure readings (vector-free bitmap figures).

Ink is a pixel with gray value below `dark` (default 110 of 255). The y axis is the leftmost column
whose longest vertical run of ink (gaps up to `gap` px bridged, since the scanned axis lines are
broken) spans at least `frac` of the image height; the x axis is the lowest row whose bridged
horizontal run spans at least `frac` of the width. The y ticks stick out to the left of the y axis:
they are the ink runs found in most of the columns between `tick_far` and `tick_near` px left of the
axis (the x axis line, which also sticks out to the left, is the tick at 0). The tick rows are
matched in order (top to bottom) to the printed labels the caller passes, the ones seen on the
figure, and the axis value(row) is fitted to them by least squares; the misfit is the largest
residual at a tick in pixels, at least 0.5 px.
"""
import numpy as np


def gray(image):
    a = np.asarray(image, dtype=float)
    return a[..., :3].mean(axis=2) if a.ndim == 3 else a


def runs(v):
    """(start, end exclusive) of the runs of True in a 1-D boolean array."""
    v = np.asarray(v, dtype=bool)
    d = np.diff(np.concatenate([[0], v.astype(int), [0]]))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def bridged_longest(v, gap):
    best = (0, 0, 0)
    rs = runs(v)
    if not rs:
        return best
    s, e = rs[0]
    for a, b in rs[1:]:
        if a - e <= gap:
            e = b
        else:
            if e - s > best[0]:
                best = (e - s, s, e)
            s, e = a, b
    if e - s > best[0]:
        best = (e - s, s, e)
    return best


def y_axis(ink, frac=0.6, gap=20, x_max=None):
    h, w = ink.shape
    for c in range(0, x_max or w):
        L, s, e = bridged_longest(ink[:, c], gap)
        if L >= frac * h:
            cols = [c]
            while bridged_longest(ink[:, cols[-1] + 1], gap)[0] >= frac * h:
                cols.append(cols[-1] + 1)
            return float(np.mean(cols)), cols[0], cols[-1], s, e
    raise ValueError("no y axis found")


def x_axis(ink, frac=0.6, gap=20):
    h, w = ink.shape
    for r in range(h - 1, -1, -1):
        L, s, e = bridged_longest(ink[r, :], gap)
        if L >= frac * w:
            rows = [r]
            while bridged_longest(ink[rows[-1] - 1, :], gap)[0] >= frac * w:
                rows.append(rows[-1] - 1)
            return float(np.mean(rows)), min(rows), max(rows), s, e
    raise ValueError("no x axis found")


def y_ticks(ink, col_left, tick_far, tick_near, r0=0, r1=None):
    """Rows (centres) of ink runs present in at least 60% of the columns tick_far..tick_near px left
    of the axis's left edge `col_left`."""
    cols = [int(col_left) - k for k in range(tick_near, tick_far + 1)]
    sub = ink[r0:r1, cols]
    hits = sub.mean(axis=1) >= 0.6
    return [r0 + (a + b - 1) / 2.0 for a, b in runs(hits)]


class Axis:
    def __init__(self, pix, vals):
        pix, vals = np.asarray(pix, float), np.asarray(vals, float)
        if len(pix) != len(vals):
            raise ValueError("%d ticks found for %d labels: %s" % (len(pix), len(vals), list(pix)))
        self.a, self.b = np.polyfit(pix, vals, 1)
        res_px = (self.a * pix + self.b - vals) / self.a
        self.misfit = max(0.5, float(np.max(np.abs(res_px))))
        self.ticks = list(zip(pix.tolist(), vals.tolist()))

    def val(self, p):
        return float(self.a * p + self.b)

    def per_px(self):
        return abs(float(self.a))
