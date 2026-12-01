"""Shared reading code for Fig. 1(d) (PDF p. 2): <x>(t) in um for five gradients, black on white.

The panel is a 300 dpi raster (each pixel a 4 x 4 block at 1200 dpi). Calibration (see _axes.py):
x from the four inner tick marks at 2...10 found on the bottom frame plus the frame lines at the
printed corner labels 0 and 12; y from the tick marks at 20, 40, 60 on the left frame plus the top
frame line at the printed corner label 80. (The label 0 sits above the bottom frame line: the y
range starts a little below 0, so the bottom frame line is not used.)

Curves: the five curves are, top to bottom, 90, 18, 9, 4.5 and 1.8 h/mm (caption). The top two are
drawn as dots, the others as dense dotted (near-solid) lines. They never cross, so a curve is
identified by its rank counted from the bottom (0 = 1.8 h/mm ... 4 = 90 h/mm); the curves that have
left the plot through the top frame are counted (dark runs touching the top frame to the left of
the column) to check that the expected number of curves is present.

At a column c, dark pixels (gray < 128) inside the frame in columns c-12...c+12 are split into
groups by vertical gaps over 24 px; each group is fitted by a straight line in (column, row) and
read at c. Where fewer groups than curves are found, curves have merged near t = 0, the lowest
first: the upper three curves are then counted from the top and read if at least one group lies
below the one taken; otherwise the position is not read (the positions in `at` start where the
curve is apart from its neighbours). The 95% interval is the fitted
centre +- (half the 4 px block, plus 3 px for the line's own scatter, plus the y calibration
misfit), widened by half of whatever the group's height after removing the slope exceeds 3 line
widths (the large separate dots of the top curve).
"""

import importlib.util
from pathlib import Path

import numpy as np


def _axes():
    spec = importlib.util.spec_from_file_location("novikova2017_axes", Path(__file__).with_name("_axes.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _groups(rows, gap):
    rows = np.sort(rows)
    if rows.size == 0:
        return []
    cut = np.flatnonzero(np.diff(rows) > gap)
    return [(int(rows[a]), int(rows[b])) for a, b in zip(np.r_[0, cut + 1], np.r_[cut, rows.size - 1])]


def read_spec(image, at, spec):
    A = _axes()
    g = A.gray(image)
    fr = A.frame(g < 128)
    xa, ya, _, _ = A.calibrate(g < 180, fr, [2, 4, 6, 8, 10], [20, 40, 60], (0, 12), (None, 80))
    dark = g < 128
    t0, b0 = fr["top"][1] + 6, fr["bottom"][0] - 6
    l0, r0 = fr["left"][1] + 6, fr["right"][0] - 6
    inside = np.zeros_like(dark)
    inside[t0:b0, l0:r0] = True
    ink = dark & inside
    # curves leaving through the top: dark runs along the band just under the top frame
    band = ink[t0:t0 + 20].any(axis=0)
    exits = [(a + b) / 2.0 for a, b in A._runs(band)]
    k = spec["rank"]
    W, GAP, LW = 12, 24, 12.0
    out = []
    for x in at:
        c = int(round(A.to_pixel(xa, x)))
        expected = 5 - sum(1 for e in exits if e < c)
        if k >= expected:
            out.append({"x": x, "y": None, "note": "this curve has left the plot through the top frame"})
            continue
        cols = np.arange(max(c - W, l0), min(c + W + 1, r0))
        if cols.size < W:  # at the right frame: a one-sided window, the line extrapolated to c
            cols = np.arange(min(c, r0) - 2 * W, min(c, r0))
        pts = [(cc, rr) for cc in cols for rr in np.flatnonzero(ink[:, cc])]
        if not pts:
            out.append({"x": x, "y": None, "note": "no ink"})
            continue
        P = np.array(pts, float)
        grp = _groups(P[:, 1], GAP)
        # near t = 0 the curves converge, the lowest (1.8 and 4.5 h/mm) merging first: the upper
        # three curves are counted from the top, the lower two from the bottom, and a curve is read
        # only if the group taken is not the one at the end where curves merge
        top_rank = expected - 1 - k
        if len(grp) == expected:
            lo_r, hi_r = sorted(grp, key=lambda r: -r[0])[k]
        elif k >= 2 and len(grp) >= top_rank + 2:
            lo_r, hi_r = sorted(grp, key=lambda r: r[0])[top_rank]
        else:
            out.append({"x": x, "y": None,
                        "note": f"{len(grp)} curves found, {expected} expected: curves merged here"})
            continue
        sel = P[(P[:, 1] >= lo_r) & (P[:, 1] <= hi_r)]
        s, m = np.polyfit(sel[:, 0] - c, sel[:, 1], 1)
        resid = sel[:, 1] - (m + s * (sel[:, 0] - c))
        # large separate dots on a steep stretch leave a taller group: widen by the excess
        spread = float(resid.max() - resid.min())
        half = 2.0 + 3.0 + ya["misfit"] + max(0.0, (spread - 3 * LW) / 2.0)
        y = A.to_value(ya, m)
        v1, v2 = A.to_value(ya, m - half), A.to_value(ya, m + half)
        out.append({"x": x, "y": y, "lo": min(v1, v2), "hi": max(v1, v2), "px": [float(c), float(m)],
                    "px_lo": float(m - half), "px_hi": float(m + half),
                    "note": f"rank {k} from the bottom of {expected}; slope {s:.2f} px/px; "
                            f"x misfit {xa['misfit']:.1f} px, y misfit {ya['misfit']:.1f} px"})
    return out
