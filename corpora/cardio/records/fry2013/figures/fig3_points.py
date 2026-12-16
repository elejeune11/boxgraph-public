"""Fig. 3 (p. 5): the six solid circles, Cact against D0 for six experimental data sets
(Carlson and Secomb 2005). Axes calibrated from the frame ticks (_common.calibrate); the
circles are the large round dark blobs inside the frame, each read at its centroid."""

import os
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _common as C  # noqa: E402

XL = [0, 20, 40, 60, 80, 100, 120]
YL = [0, 500, 1000, 1500, 2000]


def read(image, at):
    cal = C.calibrate(image, XL, YL)
    d = cal["d"].copy()
    m = int(cal["width"]) + 3
    inside = np.zeros_like(d)
    inside[int(cal["top"]) + m:int(cal["bottom"]) - m, int(cal["left"]) + m:int(cal["right"]) - m] = True
    # open with a disc much wider than the curve line, keeping only the solid circles
    r = 10
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disc = xx ** 2 + yy ** 2 <= r * r
    blobs = ndimage.binary_opening(d & inside, structure=disc)
    lab, n = ndimage.label(blobs)
    out = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        if len(rr) < 500:
            continue
        row, col = rr.mean(), cc.mean()
        rad = 0.5 * (rr.max() - rr.min() + 1)
        x = cal["xa"] + cal["xb"] * col
        y = C.val_y(cal, row)
        # interval: centroid to within a quarter of the marker radius, plus calibration misfit
        epx = 0.25 * rad + cal["ymis"]
        ex = abs(cal["xb"]) * (0.25 * rad + cal["xmis"])
        lo, hi = sorted([C.val_y(cal, row + epx), C.val_y(cal, row - epx)])
        out.append({"x": float(x), "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(col), float(row)], "px_lo": float(row - epx), "px_hi": float(row + epx),
                    "note": f"solid circle, radius {rad:.0f} px; x to +/-{ex:.2f} um"})
    out.sort(key=lambda p: p["x"])
    return out
