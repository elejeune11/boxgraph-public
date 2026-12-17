"""Shared reading helpers for this record's figures (Goldwyn & Shea-Brown 2011, Figs. 1 and 2).

Everything is found in the rendered crop itself: the axis lines (the longest dark horizontal and vertical
lines), the inward tick marks on them, and the curves by colour. Tick values are the printed axis labels,
passed in by each reading file; nothing else is typed in from the paper.
"""
import numpy as np


def masks(image):
    im = np.asarray(image)[..., :3].astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    return {
        "dark": (r + g + b) < 250,
        "black": (r < 90) & (g < 90) & (b < 90),
        "blue": (b > 110) & (b - r > 50) & (b - g > 40),
        "green": (g > 80) & (g - r > 40) & (g - b > 30),
        "red": (r > 170) & (r - g > 110) & (r - b > 110),
        "cyan": (g > 140) & (b > 140) & (r < 110),
    }


def _groups(ix):
    out, cur = [], []
    for i in ix:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def axes(image, region=None):
    """Axis lines of the plot: returns (x_axis_row, y_axis_col, row thickness, col thickness).
    region = (c0, r0, c1, r1) limits the search."""
    d = masks(image)["dark"]
    c0, r0, c1, r1 = region or (0, 0, d.shape[1], d.shape[0])
    sub = d[r0:r1, c0:c1]
    rows = sub.sum(axis=1)
    cols = sub.sum(axis=0)
    rr = [g for g in _groups(np.where(rows > 0.6 * rows.max())[0])]
    cc = [g for g in _groups(np.where(cols > 0.6 * cols.max())[0])]
    rg = max(rr, key=len)
    cg = min(cc, key=lambda g: g[0])  # the leftmost long vertical line is the y axis
    return (r0 + (rg[0] + rg[-1]) / 2, c0 + (cg[0] + cg[-1]) / 2, len(rg), len(cg), r0 + rg[0], c0 + cg[-1])


def yaxis(image, region=None):
    """The y axis as the leftmost long black vertical line: (column centre, right edge, top row, bottom row).
    Its bottom end is where the x axis is, even when a curve drawn along the x axis hides that line."""
    b = masks(image)["black"]
    c0, r0, c1, r1 = region or (0, 0, b.shape[1], b.shape[0])
    sub = b[r0:r1, c0:c1]
    cols = sub.sum(axis=0)
    cg = min(_groups(np.where(cols > 0.5 * cols.max())[0]), key=lambda g: g[0])
    mid = cg[len(cg) // 2]
    rows = np.where(sub[:, mid])[0]
    runs = max(_groups(rows), key=len)
    bottom = runs[-1]
    for r in rows[rows > bottom]:  # a curve crossing the axis may break it for a few rows
        if r - bottom <= 30:
            bottom = r
    return c0 + (cg[0] + cg[-1]) / 2, c0 + cg[-1], r0 + runs[0], r0 + bottom


def small_ticks(image, axis_row, c_lo, c_hi, depth=40, min_rows=4, max_width=16):
    """Columns of short black vertical marks within `depth` rows above `axis_row` (inward x ticks, which a
    curve along the axis may partly hide)."""
    b = masks(image)["black"]
    a = int(axis_row)
    band = b[a - depth: a + 1, int(c_lo): int(c_hi)]
    cnt = band.sum(axis=0)
    ok = (cnt >= min_rows) & (cnt <= depth)
    return [int(c_lo) + (g[0] + g[-1]) / 2 for g in _groups(np.where(ok)[0]) if len(g) <= max_width]


def xticks(image, axis_top_row, c_lo, c_hi, length=(12, 60), min_frac=0.5):
    """Centres of inward (upward) tick marks standing on the x axis whose top edge is axis_top_row."""
    d = masks(image)["dark"]
    a = int(axis_top_row)
    band = d[a - length[0]: a - 2, int(c_lo): int(c_hi)]
    full = band.sum(axis=0) >= min_frac * band.shape[0]
    return [int(c_lo) + (g[0] + g[-1]) / 2 for g in _groups(np.where(full)[0]) if len(g) <= 20]


def yticks(image, axis_right_col, r_lo, r_hi, length=(12, 60), min_frac=0.5):
    """Centres of inward (rightward) tick marks on the y axis whose right edge is axis_right_col."""
    d = masks(image)["dark"]
    a = int(axis_right_col)
    band = d[int(r_lo): int(r_hi), a + 2: a + length[0]]
    full = band.sum(axis=1) >= min_frac * band.shape[1]
    return [int(r_lo) + (g[0] + g[-1]) / 2 for g in _groups(np.where(full)[0]) if len(g) <= 20]


def fit(px, vals):
    """Least-squares line value = a + b*px; returns (a, b, max misfit in value units)."""
    px = np.asarray(px, float)
    v = np.asarray(vals, float)
    A = np.vstack([np.ones_like(px), px]).T
    (a, b), *_ = np.linalg.lstsq(A, v, rcond=None)
    mis = float(np.max(np.abs(a + b * px - v))) if len(px) > 2 else 0.0
    return float(a), float(b), mis


def column_runs(mask, col, r_lo, r_hi):
    rows = np.where(mask[int(r_lo): int(r_hi), int(col)])[0] + int(r_lo)
    return _groups(rows)


def trace_value(mask, col, r_lo, r_hi, thick, pick="mid"):
    """The centre row of a curve drawn as a stroke of thickness `thick` at column `col`, and its half-width
    in rows. A run much longer than the stroke is a steep segment: then the centreline row is where the
    horizontal midpoint of the stroke, row by row, passes the column. Returns (row, half_rows) or None."""
    runs = column_runs(mask, col, r_lo, r_hi)
    if not runs:
        return None
    if pick == "top":
        run = min(runs, key=lambda g: g[0])
    elif pick == "bottom":
        run = max(runs, key=lambda g: g[-1])
    else:
        run = max(runs, key=len)
    if len(run) <= 2.5 * thick:
        return (run[0] + run[-1]) / 2, len(run) / 2
    # steep: horizontal midpoints of the stroke in each row of the run
    c = int(col)
    mids = []
    for r in run:
        row = mask[r]
        lo = c
        while lo > 0 and row[lo - 1]:
            lo -= 1
        hi = c
        while hi < len(row) - 1 and row[hi + 1]:
            hi += 1
        mids.append((r, (lo + hi) / 2, hi - lo + 1))
    best = min(mids, key=lambda m: abs(m[1] - c))
    # vertical uncertainty: rows over which the midpoint stays within 2 px of the column
    near = [m[0] for m in mids if abs(m[1] - c) <= 2.0]
    half = (max(near) - min(near)) / 2 + thick / 2 if near else len(run) / 2
    return float(best[0]), float(max(half, thick / 2))
