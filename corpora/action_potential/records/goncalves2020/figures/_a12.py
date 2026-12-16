"""Appendix 1-figure 12 (page 44): minimal and maximal values along a path through parameter space,
drawn for each category as two thick lines (the maximum on top, the minimum below) with a light fill
between them. Panels a, b: the 15 summary statistics (in standard deviations of the samples) along the
high-probability path (a, purple) and the orthogonal path (b, magenta). Panels c, d: the 24 membrane
conductances (left, linear axis, each scaled by the factor in its label) and the 7 synaptic
conductances (right, log axis) along the same two paths. One reading gives the maxima or the minima of
one panel.

Calibration (see _ax.py): the crop holds one panel (a, b) or panels c and d one above the other (the
left or the right halves), which share their x axis ("Axes as in panel (d)"); each panel's y axis is
fitted on the tick marks left of its own y spine, matched top to bottom to the printed labels (2, 1, 0,
-1, -2 for the labels 2 sigma ... -2 sigma; 1000 ... 0; or 10^2, 10^0, 10^-2 on a log axis). The
categories are the tick marks below the lowest x spine in the crop, numbered 1.. from the left.
Reading, in each category's tick column, within the panel's rows: the runs of the line colour
(tolerance 25, which leaves out the lighter fill) that are horizontal lines (the colour extends at
least 40 px to both sides at the run's centre row; this leaves out the 'x' marks of panel b). The top
run is the maximum, the bottom run the minimum, each at its centre, +-(a quarter of the line
thickness + 2 px + misfit). A single run means the two lines touch: if it is thicker than 1.6 lines
the maximum is half a line below its top and the minimum half a line above its bottom (+-half a line);
otherwise both are its centre, the interval spanning it. A category without any line is left out.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_ax", Path(__file__).with_name("_ax.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

PURPLE, MAGENTA = (172, 156, 236), (212, 52, 140)


def _x_spines(d):
    H, W = d.shape
    rows = [r for r in range(H) if A.longest_run(d[r])[0] >= 0.5 * W]
    return [(g[0], g[-1]) for g in A.groups(rows)]


def read_panel(image, at, panel, which, labels, rgb, log=False):
    """panel: 0 = the upper (or only) panel, 1 = the lower; which: 'max' or 'min'."""
    d = A.dark(image, 60)
    H, W = d.shape
    xs = _x_spines(d)
    r_top, r_bot = xs[panel]
    lowest = xs[-1]
    # the panel's y spine: the longest vertical dark run ending at its x spine, in the left 20%
    best = None
    for c in range(0, int(0.2 * W)):
        for a, b in A.runs(d[:, c]):
            if abs(b - r_bot) <= 40 and b - a > 0.2 * H and (best is None or b - a > best[2] - best[1]):
                best = (c, a, b)
    sub = d.copy()
    sub[: best[1]] = False
    sub[best[2] + 1:] = False
    c0, c1, _, _ = A.y_spine(sub, best[0], min(best[0] + 80, W))
    top = best[1]
    yt = sorted(A.y_ticks(d, c0, top, best[2]))
    fy, iy, my = A.fit(yt, labels, log=log)
    xt = sorted(c for c, n in A.x_ticks(d, lowest[1], c1, W - 1))
    m = A.colour(image, rgb, 25)
    m[:, : c1 + 5] = False
    ths = []
    cand = {}
    for k, c in enumerate(xt, start=1):
        c = int(round(c))
        rr = []
        for a, b in A.runs(m[top:r_top - 3, c]):
            a, b = a + top, b + top
            mid = (a + b) // 2
            if m[mid, max(c - 40, 0):c + 41].all() and b - a >= 3:
                rr.append((a, b))
        cand[k] = (c, rr)
        if len(rr) >= 2:
            ths += [b - a + 1 for a, b in rr]
    th = float(np.median(ths)) if ths else 20.0

    def val(row):
        return float(fy(row))

    out = []
    for k in sorted(cand):
        c, rr = cand[k]
        if not rr:
            continue  # no range drawn for this category (100 x AB-KCa in c and d): left out
        if len(rr) >= 2:
            a, b = rr[0] if which == "max" else rr[-1]
            row = (a + b) / 2.0
            lo_r, hi_r = row + th / 4 + 2 + my, row - th / 4 - 2 - my
            note = f"{'top' if which == 'max' else 'bottom'} line"
        else:
            a, b = rr[0]
            if b - a + 1 > 1.6 * th:
                row = a + th / 2 if which == "max" else b - th / 2
                lo_r, hi_r = row + th / 2 + my, row - th / 2 - my
                note = "the two lines touch: half a line inside the merged run's edge"
            else:
                row = (a + b) / 2.0
                lo_r, hi_r = b + 1 + my, a - 1 - my
                note = "one line only (minimum and maximum coincide): its centre, interval spans it"
        y = val(row)
        out.append({"x": float(k), "y": y, "lo": min(val(lo_r), val(hi_r)), "hi": max(val(lo_r), val(hi_r)),
                    "px": [c, row], "note": note + f"; line {th:.0f} px; y misfit {my:.2f} px"})
    return out
