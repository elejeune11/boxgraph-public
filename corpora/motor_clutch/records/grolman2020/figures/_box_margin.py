"""Box-chart reader for panels where the scattered points cover the middle of each box (SI Figs.
S21 top row, S24, S25) and where _box.py's x-axis search breaks on points lying on the axis.

From the image only:
- the y axis and its calibration: _box.py's `panels` and `calibrate` (tick marks matched to the
  printed labels the caller gives; misfit reported);
- the x axis line: from the row _box.py finds, down while the row is dark over the first 300
  columns right of the y axis (points never lie there), so the anti-aliased lower half counts;
- the category ticks: dark runs of `min_len`..80 rows straight under that line, at most 14
  columns wide, left to right; the caller says how many there must be;
- each box's horizontal lines: rows where the box colour runs unbroken over at least 40% of both
  margins of the box, [c - 0.42 s, c - 0.18 s] and [c + 0.18 s, c + 0.42 s] (s = tick spacing, c
  = the category tick), which the points in the middle do not reach, and where the colour is absent
  at c +/- 0.48 s (a significance bar running on past the box is not a box line).  Diagonal
  hatching gives only short runs.  The top and bottom groups of rows are the box's edges; the
  group between them is the line inside the box.

Returned per box: y = the line inside the box, bar = the box's bottom and top.  With no line
between the edges the line coincides with an edge: y is the box middle and its interval the whole
box.  With more than one, the one nearest the box middle is taken and the note says so."""
import importlib.util
from pathlib import Path

import numpy as np


def _box():
    spec = importlib.util.spec_from_file_location("grolman2020_box", Path(__file__).with_name("_box.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _longest(row):
    best = cur = 0
    for v in row:
        cur = cur + 1 if v else 0
        best = max(best, cur)
    return best


def categories(B, im, cal, min_len=12):
    d = B._dark(im)
    H, W = d.shape
    c0 = cal["ax_col"] + 5
    r = int(cal["x_row"])
    while r + 1 < H and d[r + 1, c0:c0 + 300].mean() > 0.6:
        r += 1
    lx = {c: B._run_from(d[r + 1:, c]) for c in range(cal["ax_col"] + 3, W)}
    cats = []
    for g in B._groups([c for c, n in lx.items() if min_len <= n <= 80]):
        if len(g) <= 14:
            cats.append((g[0] + g[-1]) / 2 + 0.5)
    return cats, r


def mask(B, im, colour):
    """_box.py's colour masks, plus 'navy': blue ink of any lightness, from the dark navy
    (about RGB 25, 27, 102) of these box outlines to the bright blue of the points."""
    if colour == "navy":
        f = im.astype(float)
        r, g, b = f[..., 0], f[..., 1], f[..., 2]
        return (b - np.maximum(r, g) >= 40) & (b >= 60)
    return B.colour_mask(im, colour)


def box_lines(B, im, cal, c, sp, colour, axis_row):
    m = mask(B, im, colour)
    W = m.shape[1]
    l0, l1 = int(c - 0.42 * sp), int(c - 0.18 * sp)
    r0, r1 = int(c + 0.18 * sp), int(c + 0.42 * sp)
    need = 0.4 * (l1 - l0)
    ol, orr = int(c - 0.48 * sp), int(c + 0.48 * sp)
    rows = []
    for r in range(0, axis_row - 3):
        if _longest(m[r, l0:l1]) >= need and _longest(m[r, r0:r1]) >= need:
            outside = m[r, max(0, ol - 2):ol + 3].any() or m[r, orr - 2:min(W, orr + 3)].any()
            if not outside:
                rows.append(r)
    return B._groups(rows, gap=1)


def read(im, labels, picks, n_cats, scale="linear", min_len=12, panel=0):
    """`picks`: list of (category index, x value, colour)."""
    B = _box()
    axes = B.panels(im)
    ax = axes[panel]
    right = axes[panel + 1][0] - 5 if panel + 1 < len(axes) else im.shape[1]
    cal = B.calibrate(im, ax, right, labels, scale)
    cats, axis_row = categories(B, im, cal, min_len)
    if len(cats) != n_cats:
        raise ValueError(f"found {len(cats)} category ticks {cats}, expected {n_cats}")
    sp = float(np.mean(np.diff(cats)))
    base = f"{cal['ticks']} y ticks matched, misfit {cal['misfit']:.1f} px"
    out, left = [], []
    for ci, xv, colour in picks:
        c = cats[ci]
        groups = box_lines(B, im, cal, c, sp, colour, axis_row)
        if len(groups) < 2:
            left.append(f"x = {xv:g} (category {ci}: {len(groups)} box lines found)")
            continue
        centre = [(g[0] + g[-1]) / 2 + 0.5 for g in groups]
        thick = max(len(groups[0]), len(groups[-1]), 3)
        top, bot = centre[0], centre[-1]
        he = thick / 2 + 1.5 + cal["misfit"]
        bt, bb = B.to_value(cal, top), B.to_value(cal, bot)
        bto, bbo = B.to_value(cal, top - he), B.to_value(cal, bot + he)
        note = f"{base}; category {ci} at column {c:.0f}; box lines at rows " + \
            ", ".join(f"{x:.0f}" for x in centre)
        mids = list(range(1, len(groups) - 1))
        if not mids:
            mid = 0.5 * (top + bot)
            y, lo, hi = B.to_value(cal, mid), min(bto, bbo), max(bto, bbo)
            note += "; no line between the box's edges: the line inside coincides with an edge, " \
                    "y is the box middle and its interval the whole box"
        else:
            k = min(mids, key=lambda i: abs(centre[i] - 0.5 * (top + bot)))
            if len(mids) > 1:
                note += f"; {len(mids)} lines between the edges, the one nearest the box middle taken"
            mid = centre[k]
            h = len(groups[k]) / 2 + 1.5 + cal["misfit"]
            y = B.to_value(cal, mid)
            a, b = B.to_value(cal, mid - h), B.to_value(cal, mid + h)
            lo, hi = min(a, b), max(a, b)
            note += "; y = the line inside the box, bar = the box's bottom and top"
        out.append({"x": xv, "y": float(y), "lo": float(lo), "hi": float(hi),
                    "bar_lo": float(min(bt, bb)), "bar_hi": float(max(bt, bb)),
                    "bar_lo_outer": float(min(bto, bbo)), "bar_hi_outer": float(max(bto, bbo)),
                    "px": [c, mid], "px_lo": top, "px_hi": bot, "note": note})
    if left:
        for d in out:
            d["note"] += "; left out: " + "; ".join(left)
    return sorted(out, key=lambda d: d["x"])
