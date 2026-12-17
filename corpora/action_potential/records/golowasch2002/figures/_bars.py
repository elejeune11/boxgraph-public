"""Fig. 2 right panels (p. 2): bar charts of gmaxNa (left bar) and 4 x gmaxKd (right bar), solid
black bars on a 0-400 mS/cm2 axis. Ink is gray < 110. The figure is a coarse bitmap: the y axis
line is broken in places and the x axis line steps by one raster pixel along its length (the 0
tick at its left end lies a raster row lower than the line under the bars), so a bar's height is
measured from the axis line directly under it, not from the 0 tick.

Scale: the x axis line is the band of rows, within 24 px above the lowest row whose ink run (gaps
up to 20 px bridged) spans 10% of the width, that hold such runs. Its left end is the end of the
0 tick, whose thickness gives the raster pixel q. The other y ticks stick out left of the y axis
line from the same column: they are the rows with ink in most of the 10 columns from 2 px right of
that end, matched top to bottom to the printed labels 400, 300, 200, 100, 0 and fitted by least
squares (misfit: the largest residual, at least 0.5 px); only the fitted slope is used.

Bars: the runs of columns, more than 60 px right of the ticks' left end, with ink 30 px above the
axis band; the two widest are the Na bar (left) and the Kd x 4 bar (right). `at` holds the bar's
position: "1" for the left bar, "2" for the right. In each of the bar's central columns (its
middle half) the bar is the run of ink from its first row from the top: the top edge is that row
less half a pixel; the run continues through the axis line, whose centre is the run's last row less
(q - 1)/2. The value is (centre - top edge) times the slope, at the median over the columns. 95%
interval: half the spread of those heights plus one pixel, the misfit, and q/2 for each of the two
edges of the raster, in quadrature.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _g as G  # noqa: E402


def read(image, at, dark=110):
    g = G.gray(image)
    ink = g < dark
    h, w = ink.shape
    long_rows = [r for r in range(h) if G.bridged_longest(ink[r, :], 20)[0] >= 0.1 * w]
    R = long_rows[-1]
    band = [r for r in long_rows if r >= R - 24]
    xs = min(G.bridged_longest(ink[r, :], 20)[1] for r in band)
    zrows = G.runs(ink[:, xs + 4])
    z = [ab for ab in zrows if ab[0] <= R <= ab[1] + 1][0]
    q = z[1] - z[0]
    hits = ink[:z[1] + 1, xs + 2:xs + 12].mean(axis=1) >= 0.6
    yt = [(a + b - 1) / 2.0 for a, b in G.runs(hits)]
    ya = G.Axis(yt, [400, 300, 200, 100, 0])
    per = ya.per_px()
    base = min(band) - 30
    tall = ink[base, :].copy()
    tall[:xs + 60] = False      # the y axis line and its ticks
    bars = sorted(G.runs(tall), key=lambda ab: ab[1] - ab[0], reverse=True)[:2]
    bars = sorted(bars)
    out = []
    for xs_ in at:
        x = float(xs_)
        a, b = bars[int(round(x)) - 1]
        wb = b - a
        cols = range(a + wb // 4, b - wb // 4)
        heights, tops, zeros = [], [], []
        for c in cols:
            r0 = int(np.where(ink[:, c])[0][0])
            run = [ab for ab in G.runs(ink[:, c]) if ab[0] == r0][0]
            top = r0 - 0.5
            zero = (run[1] - 1) - (q - 1) / 2.0
            tops.append(top)
            zeros.append(zero)
            heights.append(zero - top)
        H = float(np.median(heights))
        e = float(np.sqrt(((max(heights) - min(heights)) / 2 + 1.0) ** 2 + ya.misfit ** 2 + 2 * (q / 2.0) ** 2))
        top = float(np.median(tops))
        out.append({"x": x, "y": H * per, "lo": (H - e) * per, "hi": (H + e) * per,
                    "px": [(a + b - 1) / 2.0, top], "px_lo": top - e, "px_hi": top + e,
                    "note": "height over columns %d-%d: top rows %.1f-%.1f, axis centre rows %.1f-%.1f; "
                            "ticks %s; y misfit %.2f px, raster %d px"
                            % (cols[0], cols[-1], min(tops), max(tops), min(zeros), max(zeros),
                               [round(t, 1) for t, _ in ya.ticks], ya.misfit, q)})
    return out
