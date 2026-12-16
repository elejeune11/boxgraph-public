"""Shared reading code for the figures of Teeter et al. (2018), born-digital vector plots.

Calibration, from the image only:
- a mask of the axis colour (black, or the red of a right-hand ARI axis) is taken;
- an axis is the column (or row) with the longest run of that mask; tick marks are the rows
  (columns) where the mask extends from the axis line, outward or inward, by more than the
  line's own width; neighbouring rows are grouped into one tick and the evenly spaced subset
  (boxgraph.digitize.regular_ticks) is matched in order to the printed labels the caller passes;
- a straight line is fitted (boxgraph.digitize.Axis) and its largest misfit in pixels widens
  every interval.

Reading a polyline at a vertex (the x position of a category or of a plotted point):
- the curve's colour mask is taken inside the plot frame;
- on each side of the vertex, in columns from `near` to `far` pixels away, the centre of the
  run of mask pixels nearest the previous centre (or the thickest run, for a thick line) is
  found column by column; a straight line is fitted per side and extrapolated to the vertex;
- the value is the mean of the sides' extrapolations (one side at the frame's edge); the 95%
  interval is half the disagreement between the sides plus the fit scatter, plus one pixel for
  the drawn line's anti-aliasing, plus the calibration misfit.
"""

from __future__ import annotations

import numpy as np

from boxgraph import digitize as D


def rgb(image):
    return image[..., :3].astype(float)


def mask_black(image, thr=110):
    return rgb(image).max(axis=2) < thr


def mask_color(image, color, tol=60.0):
    c = np.asarray(color, float)
    return np.sqrt(((rgb(image) - c) ** 2).sum(axis=2)) < tol


def _groups(idx, gap=1):
    out, cur = [], []
    for p in list(idx) + [None]:
        if cur and (p is None or p - cur[-1] > gap):
            out.append((cur[0], cur[-1]))
            cur = []
        if p is not None:
            cur.append(p)
    return out


def _longest(v):
    n, a, b = D._longest_run(v, gap=1)
    return n, a, b


def vaxis(mask, cols=None, pick="longest"):
    """A vertical axis line in `mask`: column, row span, line width, ticks (out-left, in-right)."""
    W = mask.shape[1]
    cols = range(W) if cols is None else range(max(cols[0], 0), min(cols[1], W))
    runs = [(c, *_longest(mask[:, c])) for c in cols]
    best = max(r[1] for r in runs)
    cand = [r for r in runs if r[1] >= 0.97 * best]
    c0 = min(r[0] for r in cand) if pick == "first" else (max(r[0] for r in cand) if pick == "last" else cand[0][0])
    group = [r for r in cand if abs(r[0] - c0) <= 8]
    ca, cb = min(r[0] for r in group), max(r[0] for r in group)
    r0 = int(np.median([r[2] for r in group]))
    r1 = int(np.median([r[3] for r in group]))
    width = cb - ca + 1
    left, right = {}, {}
    for r in range(r0, r1):
        n = 0
        while ca - 1 - n >= 0 and mask[r, ca - 1 - n]:
            n += 1
        left[r] = n
        n = 0
        while cb + 1 + n < W and mask[r, cb + 1 + n]:
            n += 1
        right[r] = n
    return {"col": (ca + cb) / 2, "c0": ca, "c1": cb, "rows": (r0, r1), "width": width,
            "out": _tick_groups(left, width), "in": _tick_groups(right, width)}


def haxis(mask, rows=None, pick="last"):
    t = vaxis(mask.T, rows, pick)
    return {"row": t["col"], "r0": t["c0"], "r1": t["c1"], "cols": t["rows"], "width": t["width"],
            "up": t["out"], "down": t["in"]}


def _tick_groups(lengths, width, min_len=None):
    min_len = max(4, width) if min_len is None else min_len
    pos = sorted(p for p, n in lengths.items() if n >= min_len)
    out = []
    for a, b in _groups(pos, gap=1):
        if b - a + 1 <= 3 * width + 6:
            out.append(((a + b) / 2, max(lengths[q] for q in range(a, b + 1))))
    return out


def fit_axis(ticks, labels, scale="linear", drop_ends=False):
    """Match tick positions (sorted) to printed labels; returns digitize.Axis.
    `ticks` are positions (pixels); `labels` strings in increasing pixel order."""
    t = sorted(ticks)
    if len(t) > len(labels):
        t = D.regular_ticks(t)
    vals = [float(s) for s in labels]
    if len(t) < len(labels) and len(t) >= 3:
        # a tick hidden under a curve: place the found ticks by the smallest spacing
        step = float(np.min(np.diff(t)))
        idx = [int(round((p - t[0]) / step)) for p in t]
        off = [abs((p - t[0]) / step - i) for p, i in zip(t, idx)]
        if max(off) < 0.05 and idx[-1] == len(labels) - 1:
            return D.Axis(scale, [(p, vals[i]) for p, i in zip(t, idx)])
    if len(t) != len(labels):
        raise D.CalibrationError(f"found {len(t)} ticks {t}, expected {len(labels)} labels")
    return D.Axis(scale, list(zip(t, vals)))


def misfit(axis):
    return max(axis.residual_px, 0.5)


def column_centres(mask, cols, r0, r1, min_run=1, prefer=None):
    """Per column, the centre of a run of mask rows in [r0, r1); the run nearest `prefer`
    (a row), or the thickest. Returns {col: (centre, length)}."""
    out = {}
    last = prefer
    for c in cols:
        if c < 0 or c >= mask.shape[1]:
            continue
        rr = np.where(mask[r0:r1, c])[0] + r0
        runs = [(a, b) for a, b in _groups(rr.tolist(), gap=1) if b - a + 1 >= min_run]
        if not runs:
            continue
        if last is None:
            a, b = max(runs, key=lambda g: g[1] - g[0])
        else:
            a, b = min(runs, key=lambda g: abs((g[0] + g[1]) / 2 - last))
            if abs((a + b) / 2 - last) > 40:
                continue
        out[c] = ((a + b) / 2, b - a + 1)
        last = (a + b) / 2
    return out


def vertex(mask, col, box, near=10, far=70, min_run=1, prefer=None):
    """The row of a polyline at column `col`, extrapolated from each side.
    box = (c0, r0, c1, r1), the plot interior. Returns (row, half_px, note) or None."""
    c0, r0, c1, r1 = box
    fits = []
    need = max(20, (far - near) // 6)
    for sgn in (-1, 1):
        cols = [int(round(col + sgn * k)) for k in range(near, far)]
        cols = [c for c in cols if c0 + 2 <= c <= c1 - 2]
        if len(cols) < need:
            continue
        cc = column_centres(mask, cols, r0, r1, min_run=min_run, prefer=prefer)
        if cc:
            # keep only columns where the line shows its full drawn width (a line partly
            # covered by another one drawn on top has a shifted centre)
            w = float(np.median([v[1] for v in cc.values()]))
            cc = {c: v for c, v in cc.items() if 0.85 * w <= v[1] <= 1.3 * w}
        if len(cc) < need:
            continue
        xs = np.array(sorted(cc))
        ys = np.array([cc[c][0] for c in xs])
        k, b = np.polyfit(xs, ys, 1)
        resid = float(np.std(ys - (k * xs + b)))
        val = k * col + b
        # sensitivity to the window: refit on the nearer and the farther half of the columns
        d = np.abs(xs - col)
        mid = np.median(d)
        alt = []
        for sel in (d <= mid, d >= mid):
            if sel.sum() >= 10 and np.ptp(xs[sel]) > 5:
                k2, b2 = np.polyfit(xs[sel], ys[sel], 1)
                alt.append(k2 * col + b2)
        sens = max([abs(a - val) for a in alt], default=0.0)
        fits.append((val, resid + sens / 2))
    if not fits:
        return None
    vals = [f[0] for f in fits]
    row = float(np.mean(vals))
    spread = (max(vals) - min(vals)) / 2 if len(vals) == 2 else 0.0
    half = spread + 2 * max(f[1] for f in fits) + 1.0
    note = "two sides agree within %.1f px" % (2 * spread) if len(vals) == 2 else "one side only (frame edge)"
    return row, half, note


def line_width_px(mask):
    """The drawn width of a line: the median vertical run length of its mask, at least 2 px
    (a vertical run is longer than the width on a slope, so this errs wide)."""
    lens = []
    for c in range(0, mask.shape[1], 3):
        rr = np.where(mask[:, c])[0]
        lens += [b - a + 1 for a, b in _groups(rr.tolist(), gap=1)]
    return int(max(2, np.median(lens))) if lens else 2


def reading(x, y_axis, row, half, col, extra_px=0.0, note=""):
    h = half + misfit(y_axis) + extra_px
    y = y_axis.to_value(row)
    a, b = y_axis.to_value(row + h), y_axis.to_value(row - h)
    return {"x": float(x), "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
            "px": [float(col), float(row)], "px_lo": float(row - h), "px_hi": float(row + h), "note": note}
