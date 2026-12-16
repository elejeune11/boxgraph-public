"""Appendix 1-figure 13 (page 44): log posterior probability log p(theta|x) along the high-probability path
(purple line) and the orthogonal path (pink line ending in the pink point labelled 2), against the
normalized distance along the path.

Calibration (see _ax.py): y from the six tick marks left of the y spine, matched top to bottom to -10,
-20, ..., -60; x from the seven tick marks below the x spine matched to 0, 1, ..., 6.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("_ax", Path(__file__).with_name("_ax.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)

PURPLE, PINK = (136, 100, 188), (208, 48, 136)


def calibrate(image):
    d = A.dark(image, 40)
    H, W = d.shape
    yc0, yc1, yr0, yr1 = A.y_spine(d, 0, W // 4)
    xr0, xr1, xc0, xc1 = A.x_spine(d, H // 2, H)
    yt = sorted(A.y_ticks(d, yc0, yr0, yr1))
    fy, iy, my = A.fit(yt, [-10, -20, -30, -40, -50, -60])
    xt = sorted(c for c, n in A.x_ticks(d, xr1, xc0, xc1))
    fx, ix, mx = A.fit(xt, [0, 1, 2, 3, 4, 5, 6])
    return d, (yc1, xr0), (fy, iy, my), (fx, ix, mx)


def read_line(image, at):
    """The purple line: in the column of each x, the run of the line's colour (tolerance 30, which
    leaves out the lighter purple markers); its centre is the value, +-(a quarter of the run + 2 px +
    misfit). The line is the connected patches of its colour at least 0.15 crop-widths wide that start
    in the top 60% of the crop (the pink line crossing it cuts it in two); the legend's sample line
    (bottom right) and specks are left out."""
    d, (yc1, xr0), (fy, iy, my), (fx, ix, mx) = calibrate(image)
    per = abs(float(fy(0.0)) - float(fy(1.0)))
    m = A.colour(image, PURPLE, 30)
    m[:, : yc1 + 5] = False
    m[xr0 - 5:, :] = False
    lab, n = ndimage.label(m)
    keep = np.zeros(n + 1, bool)
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        keep[k] = sl[1].stop - sl[1].start >= 0.15 * m.shape[1] and sl[0].start < 0.6 * m.shape[0]
    m = keep[lab]
    out = []
    for xs in at:
        x = float(xs)
        c = int(round(float(ix(x))))
        rr = A.runs(m[:, c])
        if not rr:
            out.append({"x": x, "y": None, "note": "line not visible in this column (under a marker)"})
            continue
        a, b = max(rr, key=lambda t: t[1] - t[0])
        row = (a + b) / 2.0
        y = float(fy(row))
        dy = ((b - a + 1) / 4.0 + 2 + my) * per
        out.append({"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [c, row],
                    "note": f"line {b - a + 1} px; y misfit {my:.2f} px, x misfit {mx:.2f} px"})
    return out


def read_point2(image, at):
    """The pink point 2: the pink mask eroded by 15 px (which removes the pink line, the pink label
    '2' and the legend's sample line, all thinner than 30 px) leaves the filled disc; the centroid of
    its largest remaining patch is the point. Its x and y are read with +-(4 px + misfit)."""
    d, (yc1, xr0), (fy, iy, my), (fx, ix, mx) = calibrate(image)
    m = A.colour(image, PINK, 45)
    m[:, : yc1 + 5] = False
    e = ndimage.binary_erosion(m, iterations=15)
    lab, n = ndimage.label(e)
    sizes = ndimage.sum(e, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    r, c = ndimage.center_of_mass(e, lab, k)
    x, y = float(fx(c)), float(fy(r))
    dx = abs(float(fx(c + 4 + mx)) - x)
    dy = abs(float(fy(r + 4 + my)) - y)
    return [{"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [c, r],
             "note": f"centre of the filled disc; x read +-{dx:.3f}; y misfit {my:.2f} px"}]
