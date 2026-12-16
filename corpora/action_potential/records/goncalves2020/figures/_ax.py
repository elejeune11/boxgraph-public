"""Shared calibration and colour helpers for the figure readings of goncalves2020.

The paper's plots are vector graphics (matplotlib): each axis is a black spine with short black tick
marks. Calibration, from the image only:
- a spine is the longest dark vertical (y) or horizontal (x) run in the region given;
- tick marks are short dark runs touching the spine (a gap of up to 3 anti-aliased pixels allowed) on its outer side (left of a y spine, below an
  x spine), grouped into marks; their centres are matched, in order, to the printed tick labels the
  reading names (the labels are the only numbers typed in);
- the axis is a straight line (in log10 for a log axis) fitted through the matched ticks; the largest
  misfit (in pixels, at least half a pixel) is added to every interval.
"""
import numpy as np


def dark(image, level=110):
    return image[..., :3].max(axis=2) < level


def colour(image, rgb, tol=60):
    """Pixels within `tol` (max channel difference) of the colour `rgb`."""
    out = np.ones(image.shape[:2], bool)
    for i in range(3):
        ch = image[..., i].astype(np.int16)
        out &= np.abs(ch - int(rgb[i])) <= tol
    return out


def groups(idx, gap=1):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def runs(v, gap=1):
    idx = np.nonzero(v)[0]
    return [(g[0], g[-1]) for g in groups(idx, gap)] if len(idx) else []


def longest_run(v):
    best = (0, 0, -1)
    for a, b in runs(v):
        if b - a + 1 > best[0]:
            best = (b - a + 1, a, b)
    return best


def y_spine(d, c0=0, c1=None):
    """The y spine: (first column, last column, top row, bottom row) of the longest vertical dark run
    among columns c0..c1."""
    c1 = d.shape[1] if c1 is None else c1
    lens = [(longest_run(d[:, c]), c) for c in range(c0, c1)]
    (n, r0, r1), c = max(lens, key=lambda t: t[0][0])
    mid = (r0 + r1) // 2
    lo = hi = c
    while lo - 1 >= 0 and d[mid, lo - 1] and longest_run(d[:, lo - 1])[0] >= 0.5 * n:
        lo -= 1
    while hi + 1 < d.shape[1] and d[mid, hi + 1] and longest_run(d[:, hi + 1])[0] >= 0.5 * n:
        hi += 1
    return lo, hi, r0, r1


def x_spine(d, r0=0, r1=None):
    """The x spine: (first row, last row, left column, right column)."""
    r1 = d.shape[0] if r1 is None else r1
    lens = [(longest_run(d[r]), r) for r in range(r0, r1)]
    (n, c0, c1), r = max(lens, key=lambda t: t[0][0])
    mid = (c0 + c1) // 2
    lo = hi = r
    while lo - 1 >= 0 and d[lo - 1, mid] and longest_run(d[lo - 1])[0] >= 0.5 * n:
        lo -= 1
    while hi + 1 < d.shape[0] and d[hi + 1, mid] and longest_run(d[hi + 1])[0] >= 0.5 * n:
        hi += 1
    return lo, hi, c0, c1


def y_ticks(d, sc0, top, bottom, min_len=8, max_len=250):
    """Centres (rows) of tick marks left of a y spine whose first column is sc0."""
    rows = []
    for r in range(max(top - 5, 0), min(bottom + 6, d.shape[0])):
        k = 0
        while k < 3 and sc0 - 1 - k >= 0 and not d[r, sc0 - 1 - k]:
            k += 1
        n = 0
        while sc0 - 1 - k - n >= 0 and d[r, sc0 - 1 - k - n]:
            n += 1
        if min_len <= n <= max_len:
            rows.append(r)
    return [(g[0] + g[-1]) / 2.0 for g in groups(rows) if len(g) <= 60]


def x_ticks(d, sr1, left, right, min_len=8, max_len=250):
    """Centres (columns) of tick marks below an x spine whose last row is sr1, and their lengths."""
    cols, lens = [], {}
    for c in range(max(left - 5, 0), min(right + 6, d.shape[1])):
        k = 0
        while k < 3 and sr1 + 1 + k < d.shape[0] and not d[sr1 + 1 + k, c]:
            k += 1
        n = 0
        while sr1 + 1 + k + n < d.shape[0] and d[sr1 + 1 + k + n, c]:
            n += 1
        if min_len <= n <= max_len:
            cols.append(c)
            lens[c] = n
    out = []
    for g in groups(cols):
        if len(g) <= 60:
            out.append(((g[0] + g[-1]) / 2.0, max(lens[c] for c in g)))
    return out


def fit(px, vals, log=False):
    """Straight-line fit value(px); returns (function, inverse, misfit in px)."""
    px = np.asarray(px, float)
    u = np.log10(vals) if log else np.asarray(vals, float)
    b, a = np.polyfit(px, u, 1)
    mis = float(np.max(np.abs(px - (u - a) / b))) if len(px) > 2 else 0.0
    mis = max(mis, 0.5)

    def f(p):
        v = a + b * np.asarray(p, float)
        return 10.0 ** v if log else v

    def inv(v):
        uu = np.log10(v) if log else np.asarray(v, float)
        return (uu - a) / b

    return f, inv, mis


def centre_run(mask_col, near, max_dist=60):
    """Centre and extent of the run of True in a column (1-D) closest to `near` (row)."""
    best = None
    for a, b in runs(mask_col):
        dist = 0 if a <= near <= b else min(abs(a - near), abs(b - near))
        if dist <= max_dist and (best is None or dist < best[0]):
            best = (dist, a, b)
    if best is None:
        return None
    return (best[1] + best[2]) / 2.0, best[1], best[2]
