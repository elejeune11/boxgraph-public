"""Fig. 3C histograms (p. 2): gray bars (gray about 185) with a dark outline. See _g.py for the axes;
here ink is gray < 140 and the y ticks are looked for 2-7 px left of the axis line (they are short).

The figure is a coarse raster embedded in the PDF: one of its pixels is about as wide as the x axis
line, q (8 px at 1200 dpi), so every edge is uncertain by about q/2.

The x axis is calibrated from its ticks below the axis line (ink runs present in most of the rows
8-14 px below the line's lower edge, clear of the stubs the bar outlines leave just under it),
matched left to right to the printed labels. At each x position, in the column and the `half`
columns on either side, the first ink row from the top of the image is the upper edge of the bar's
top outline (nothing else is drawn above a bar at the bin centres); the outline, drawn centred on
the bar's edge and as thick as the axis line, has its centre (q - 1)/2 rows lower. This also holds
for a bar of 1 count, whose outline merges with the x axis line. The value is read at the median of
those centres. 95% interval: half the spread of the centres plus one pixel, the y misfit and the
raster quantisation q/2, added in quadrature.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _g as G  # noqa: E402


def x_ticks(ink, row_bottom, c0, c1, near=8, far=14):
    rows = [int(row_bottom) + k for k in range(near, far + 1)]
    sub = ink[rows, c0:c1]
    hits = sub.mean(axis=0) >= 0.6
    return [c0 + (a + b - 1) / 2.0 for a, b in G.runs(hits)]


def calibrate(image, ylabels, xlabels, dark=140):
    g = G.gray(image)
    ink = g < dark
    xr, xr0, xr1, xs, xe = G.x_axis(ink)
    yc, yc0, yc1, ys, ye = G.y_axis(ink, x_max=ink.shape[1] // 2)
    yt = G.y_ticks(ink, yc0, tick_far=7, tick_near=2, r0=0, r1=xr1 + 3)
    ya = G.Axis(yt, ylabels)
    xt = x_ticks(ink, xr1, yc0 - 5, ink.shape[1])
    xa = G.Axis(xt, xlabels)
    return g, ink, xa, ya, xr0, xr1


def read(image, at, ylabels, xlabels, half=4, dark=140):
    g, ink, xa, ya, xr0, xr1 = calibrate(image, ylabels, xlabels, dark)
    q = xr1 - xr0 + 1
    out = []
    for xs in at:
        x = float(xs)
        c = (x - xa.b) / xa.a
        centres = []
        for cc in range(int(round(c)) - half, int(round(c)) + half + 1):
            rows = np.where(ink[:xr0, cc])[0]
            centres.append(float(rows[0]) + (q - 1) / 2.0 if len(rows) else None)
        if any(v is None for v in centres):
            out.append({"x": x, "y": None, "note": "no outline found above the axis"})
            continue
        top = float(np.median(centres))
        e = float(np.sqrt(((max(centres) - min(centres)) / 2 + 1.0) ** 2 + ya.misfit ** 2 + (q / 2.0) ** 2))
        y, y1, y2 = ya.val(top), ya.val(top - e), ya.val(top + e)
        out.append({"x": x, "y": y, "lo": min(y1, y2), "hi": max(y1, y2), "px": [float(c), top],
                    "px_lo": top - e, "px_hi": top + e,
                    "note": "outline centre over %d columns, rows %.1f-%.1f; y misfit %.2f px, x misfit %.2f px, raster %d px"
                            % (len(centres), min(centres), max(centres), ya.misfit, xa.misfit, q)})
    return out
