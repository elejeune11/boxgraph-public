"""Appendix 1-figure 14c (page 45): z-scored summary features of the pyloric network (15 statistics, the
tick marks below the x spine numbered 1.. from the left, in tick-label order from T): for each, a box
plot over 500 samples (left: from the posterior, purple; right: from the factorized posterior, pink;
"maximum, 75% quantile, median, 25% quantile, and minimum") and a green 'x' at the value of the
experimental observation.

Calibration (see _ax.py): y from the five tick marks left of the y spine, matched top to bottom to the
labels 2 sigma, sigma, 0, -sigma, -2 sigma read as 2, 1, 0, -1, -2; x categories from the tick marks.

Box plots (read_box): the box is a light fill without outline, the median and the whisker caps are
lines of the darker colour, and the whisker line runs down the tick column. In the column 0.6 cap
half-widths right of the tick (the cap's width measured at the topmost dark row in the tick column)
the dark runs are, top to bottom, the maximum cap, the median and the minimum cap; with three runs the
median is the middle one; with two, the median has merged with a cap and is read as the centre of the
thicker run with an interval spanning it; with one (a box so small that caps and median touch) the
median is its centre, the interval spanning it, and the whisker ends are the run's top and bottom
edges (an outer bound). Value: the median, +-(a quarter of the line + 2 px + the
misfit); error-bar ends: the caps (error_bars: range).

Observation marks (read_obs): the green pixels form one connected 'x' per statistic; each 'x' is
assigned to the nearest tick on its left, and its centroid (the crossing of its two strokes) is the
value, +-(3 px + the misfit).
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("_ax", Path(__file__).with_name("_ax.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

GREEN = (52, 196, 92)
DARK = {"purple": (140, 100, 188), "pink": (212, 52, 140)}


def calibrate(image):
    d = A.dark(image, 40)
    H, W = d.shape
    yc0, yc1, yr0, yr1 = A.y_spine(d, 0, W // 4)
    xr0, xr1, xc0, xc1 = A.x_spine(d, H // 2, H)
    yt = sorted(A.y_ticks(d, yc0, yr0, yr1))
    fy, iy, my = A.fit(yt, [2, 1, 0, -1, -2])
    xt = sorted(c for c, n in A.x_ticks(d, xr1, xc0, xc1))
    return (yc1, xr0), (fy, iy, my), xt


def read_obs(image, at):
    (yc1, xr0), (fy, iy, my), xt = calibrate(image)
    per = abs(float(fy(0.0)) - float(fy(1.0)))
    m = A.colour(image, GREEN, 40)
    m[:, : yc1 + 5] = False
    m[xr0 - 5:, :] = False
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    big = [k + 1 for k in range(n) if sizes[k] >= 0.3 * sizes.max()]
    pts = {}
    for k in big:
        r, c = ndimage.center_of_mass(m, lab, k)
        left = [t for t in xt if t <= c]
        if not left:
            continue
        i = xt.index(left[-1]) + 1
        pts[i] = (r, c)
    out = []
    for i in range(1, len(xt) + 1):
        if i not in pts:
            out.append({"x": float(i), "y": None, "note": "no green mark for this statistic"})
            continue
        r, c = pts[i]
        y = float(fy(r))
        dy = (3 + my) * per
        out.append({"x": float(i), "y": y, "lo": y - dy, "hi": y + dy, "px": [c, r],
                    "note": f"centre of the green x; y misfit {my:.2f} px"})
    return out


def read_box(image, at, which):
    (yc1, xr0), (fy, iy, my), xt = calibrate(image)
    per = abs(float(fy(0.0)) - float(fy(1.0)))
    m = A.colour(image, DARK[which], 30)
    m[xr0 - 5:, :] = False
    out = []
    for k, c in enumerate(xt, start=1):
        c = int(round(c))
        rows = np.nonzero(m[:, c - 2:c + 3].any(axis=1))[0]
        if not len(rows):
            out.append({"x": float(k), "y": None, "note": "no box at this tick"})
            continue
        top = int(rows.min())
        segs = [(a, b) for a, b in A.runs(m[top + 4]) if a <= c + 2 and b >= c - 2]
        a, b = segs[0]
        cc = int(round(c + 0.6 * (b - a) / 2.0))
        rr = [(a, b) for a, b in A.runs(m[:, cc - 1:cc + 2].all(axis=1)) if b - a >= 3]
        th = float(np.median([b - a + 1 for a, b in rr]))
        dy = (th / 4 + 2 + my) * per
        if len(rr) == 3:
            (a, b) = rr[1]
            row = (a + b) / 2.0
            med = float(fy(row))
            lo, hi = med - dy, med + dy
            note = "median"
        elif len(rr) == 2:
            j = 0 if rr[0][1] - rr[0][0] >= rr[1][1] - rr[1][0] else 1
            a, b = rr[j]
            row = (a + b) / 2.0
            med = float(fy(row))
            lo, hi = float(fy(b + 2 + my)), float(fy(a - 2 - my))
            note = "median merged with a cap: centre of the merged run, interval spans it"
        elif len(rr) == 1:
            a, b = rr[0]
            row = (a + b) / 2.0
            med = float(fy(row))
            lo, hi = float(fy(b + 2 + my)), float(fy(a - 2 - my))
            note = "caps and median merged into one run: its centre, interval spans it"
        else:
            out.append({"x": float(k), "y": None, "note": f"{len(rr)} dark runs, not 1 to 3"})
            continue
        mx = float(fy((rr[0][0] + rr[0][1]) / 2.0))
        mn = float(fy((rr[-1][0] + rr[-1][1]) / 2.0))
        if len(rr) == 1:
            mx, mn = float(fy(rr[0][0])), float(fy(rr[0][1]))
        out.append({"x": float(k), "y": med, "lo": lo, "hi": hi, "px": [cc, row],
                    "bar_lo": mn, "bar_hi": mx, "bar_lo_outer": mn - dy, "bar_hi_outer": mx + dy,
                    "px_lo": (rr[0][0] + rr[0][1]) / 2.0, "px_hi": (rr[-1][0] + rr[-1][1]) / 2.0,
                    "note": note + f"; lines {th:.0f} px; y misfit {my:.2f} px"})
    return out
