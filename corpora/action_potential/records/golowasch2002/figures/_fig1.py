"""Fig. 1 (p. 2): measured peak conductances of 22 IC neurons, black down-triangles in three columns
(Kd, KCa/3, A). See _g.py for the y axis (ink: gray < 110; ticks 5-25 px left of the axis line,
matched top to bottom to the printed labels 4, 3, 2, 1, 0; the 0 tick is the x axis line).

Most triangles overlap into one blob per column, so single values cannot be told apart; only the
largest and the smallest value of each column can be read: the top of the column's ink is the flat
top edge of the highest triangle, its bottom the tip of the lowest. The marker height h is the
median height of the connected ink pieces that are single triangles (height below 1.2 times width),
measured on the image. A triangle's value is taken at the centre of its box (h/2 from either edge).
The 95% interval adds in quadrature: h/6 (the box centre against the triangle's centroid, h/3 from
the flat edge, since which point the plotting program put on the value is unknown), half the raster
pixel q/2 (q: the x axis line thickness; the figure is a coarse bitmap), one pixel for the edge and
the y misfit.

`at` gives the x positions as preparation ranks: the first (rank 1) is read as the smallest value,
the last (rank 22) as the largest; any other rank cannot be read and is returned without a value.
"""
import os
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _g as G  # noqa: E402


def read_column(image, at, column, dark=110):
    g = G.gray(image)
    ink = g < dark
    yc, yc0, yc1, ys, ye = G.y_axis(ink, x_max=ink.shape[1] // 2)
    xr, xr0, xr1, xs, xe = G.x_axis(ink)
    ya = G.Axis(G.y_ticks(ink, yc0, tick_far=25, tick_near=5, r0=0, r1=xr1 + 3), [4, 3, 2, 1, 0])
    q = xr1 - xr0 + 1
    reg = ink.copy()
    reg[:, :yc1 + 20] = False
    reg[xr0 - 15:, :] = False
    cols = G.runs(reg.any(axis=0))
    if len(cols) != 3:
        raise ValueError("expected 3 columns of markers, found %d" % len(cols))
    lab, n = ndimage.label(reg)
    single = [s for s in ndimage.find_objects(lab)
              if (s[0].stop - s[0].start) < 1.2 * (s[1].stop - s[1].start)]
    h = float(np.median([s[0].stop - s[0].start for s in single]))
    c0, c1 = cols[column]
    rows = np.where(reg[:, c0:c1].any(axis=1))[0]
    top, bottom = float(rows[0]), float(rows[-1])
    mid = (c0 + c1 - 1) / 2.0
    e = float(np.sqrt((h / 6) ** 2 + (q / 2.0) ** 2 + 1.0 + ya.misfit ** 2))
    out = []
    for i, xs_ in enumerate(at):
        x = float(xs_)
        if i == 0:
            r, what = bottom - h / 2, "smallest: tip of the lowest triangle (row %d) minus h/2" % bottom
        elif i == len(at) - 1:
            r, what = top + h / 2, "largest: top edge of the highest triangle (row %d) plus h/2" % top
        else:
            out.append({"x": x, "y": None, "note": "overlapping triangles: only the extremes can be read"})
            continue
        y, y1, y2 = ya.val(r), ya.val(r - e), ya.val(r + e)
        out.append({"x": x, "y": y, "lo": min(y1, y2), "hi": max(y1, y2), "px": [mid, r],
                    "px_lo": r - e, "px_hi": r + e,
                    "note": "%s; marker height %.0f px from %d single triangles; y misfit %.2f px, raster %d px"
                            % (what, h, len(single), ya.misfit, q)})
    return out
