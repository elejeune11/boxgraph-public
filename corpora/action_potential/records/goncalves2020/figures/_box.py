"""Box plots of conditional correlations (Fig. 6e, page 14): for each parameter pair (the tick marks below
the x spine, numbered 1.. from the left) a box with median, 25% and 75% quantiles and whiskers to the
minimum and maximum (the caption: "maximum, 75% quantile, median, 25% quantile, and minimum").

Calibration (see _ax.py): y from the three tick marks left of the y spine, matched top to bottom to the
printed labels 1, 0, -1; x categories from the tick marks below the x spine.
Reading, for each box: in the column 0.6 cap half-widths right of the tick (the cap's width measured
on the topmost outline in the tick column; inside the caps, clear of the whisker line that runs down
the tick column) the dark grey (unsaturated, value < 100) outline runs
are, top to bottom, the maximum cap, the box top (75%), the median, the box bottom (25%) and the minimum
cap. Each line's centre is its value. With five runs all are read; with four, the median line lies on
or next to a box edge and merges with it: the thicker of the two middle runs holds the median, which
is read as its centre with an interval spanning the whole merged run. The value is the median; the
whisker ends (minimum, maximum) are the error-bar ends (error_bars: range), widened by a quarter of the
line thickness + 2 px + the misfit; the quartiles are given in the note. The interval on the median is
the same width. The thin light-grey zero line is too light to count as outline.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_ax", Path(__file__).with_name("_ax.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def read_boxes(image, at, labels=(1.0, 0.0, -1.0)):
    d = A.dark(image, 40)
    H, W = d.shape
    yc0, yc1, yr0, yr1 = A.y_spine(d, 0, W // 4)
    xr0, xr1, xc0, xc1 = A.x_spine(d, H // 2, H)
    yt = sorted(A.y_ticks(d, yc0, yr0, yr1))
    fy, iy, my = A.fit(yt, list(labels))
    per = abs(float(fy(0.0)) - float(fy(1.0)))
    xt = sorted(c for c, n in A.x_ticks(d, xr1, xc0, xc1))
    sp = float(np.median(np.diff(xt))) if len(xt) > 1 else float(W)
    im = image[..., :3].astype(int)
    outline = ((im.max(axis=2) - im.min(axis=2)) < 25) & (im.max(axis=2) < 100)
    out = []
    for k, c in enumerate(xt, start=1):
        # the cap's half width, from the topmost outline row in the tick column
        top = int(np.nonzero(outline[: xr0 - 5, int(c)])[0].min())
        a, b = [(a, b) for a, b in A.runs(outline[top + 5]) if a <= c <= b][0]
        cc = int(round(c + 0.6 * (b - a) / 2.0))
        col = outline[: xr0 - 5, cc - 1:cc + 2].all(axis=1)
        rr = [(a, b) for a, b in A.runs(col) if b - a >= 3]
        vals = [float(fy((a + b) / 2.0)) for a, b in rr]
        th = float(np.median([b - a + 1 for a, b in rr])) if rr else 0.0
        dy = (th / 4 + 2 + my) * per
        if len(rr) == 5:
            mx, q3, med, q1, mn = vals
            row = (rr[2][0] + rr[2][1]) / 2.0
            out.append({"x": float(k), "y": med, "lo": med - dy, "hi": med + dy, "px": [cc, row],
                        "bar_lo": mn, "bar_hi": mx, "bar_lo_outer": mn - dy, "bar_hi_outer": mx + dy,
                        "px_lo": (rr[0][0] + rr[0][1]) / 2.0, "px_hi": (rr[4][0] + rr[4][1]) / 2.0,
                        "note": f"median; 75% {q3:.3f}, 25% {q1:.3f}; lines {th:.0f} px; y misfit {my:.2f} px"})
        elif len(rr) == 4:
            mx, mn = vals[0], vals[3]
            j = 1 if rr[1][1] - rr[1][0] >= rr[2][1] - rr[2][0] else 2
            a, b = rr[j]
            med = vals[j]
            lo, hi = float(fy(b + 2 + my)), float(fy(a - 2 - my))
            out.append({"x": float(k), "y": med, "lo": lo, "hi": hi, "px": [cc, (a + b) / 2.0],
                         "bar_lo": mn, "bar_hi": mx, "bar_lo_outer": mn - dy, "bar_hi_outer": mx + dy,
                         "px_lo": (rr[0][0] + rr[0][1]) / 2.0, "px_hi": (rr[3][0] + rr[3][1]) / 2.0,
                         "note": f"median merged with a box edge into one {b - a + 1} px line: its centre, "
                                 f"interval spans the merged line; y misfit {my:.2f} px"})
        else:
            out.append({"x": float(k), "y": None,
                        "note": f"{len(rr)} outline lines in the reading column, not 5: median not separable"})
    return out
