"""Fig. S2G (p. 39): memory span (GB) against tree size, on a broken y axis: the upper part (labelled
x10^0: 5.0, 10.0, 15.0) carries the orange Linked-List Memory Span line, the lower part (labelled
x10^-3: 0.0 ... 4.0) the blue Array Memory Span line. Pale orange shading fills most of both parts.

Calibration: the y axis is the thickest vertical dark line in the left third (dark < 110); it is drawn in
two segments (the break between them). The x axis is the long dark row at the bottom of the lower segment.
y ticks: dark runs of at least 12 of the 15 px left of the axis, within each segment and at least 30 px
from its ends (the break's slash marks are at the ends): 3 in the upper segment, matched to 15.0, 10.0,
5.0 from the top; 5 in the lower, matched to 4e-3 ... 0 GB from the top (the printed x10^-3 factor). x
ticks: the dark runs below the x axis right of the y axis, matched to 250, 500, ..., 1750. Straight-line
fits; the misfit widens every interval. Each line is traced (see _curves.py) in a box limited to its own
segment, by colour within 60 of the plotting library's standard blue or orange (the shading, at about
(252, 186, 133), is 130 away from the orange), seeded at tree size 1000.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
import _curves as K  # noqa: E402

BLUE, ORANGE = (31, 119, 180), (255, 127, 14)


def _calibrate(image):
    ink = C.gray(image) < 110
    H, W = ink.shape
    cs = ink[:, : W // 3].sum(axis=0)
    best = int(np.argmax(cs))
    cols = [c for c in range(W // 3) if cs[c] >= 0.9 * cs[best]]
    c_lo, c_hi = min(cols), max(cols)
    segs = [r for r in C.runs(ink[:, (c_lo + c_hi) // 2]) if r[1] - r[0] > 300]
    if len(segs) != 2:
        raise RuntimeError(f"expected two y-axis segments, found {segs}")
    (u0, u1), (l0, l1) = segs
    ticks = C.ticks_on_vertical(image, c_lo, c_hi, "out", 15, 0, H, 110, 12)
    up = [t[0] for t in ticks if u0 + 30 < t[0] < u1 - 30]
    lo = [t[0] for t in ticks if l0 + 30 < t[0] <= l1 + 5]
    if len(up) != 3 or len(lo) != 5:
        raise RuntimeError(f"expected 3 upper and 5 lower y ticks, found {up} {lo}")
    ax_up = C.Axis(up, [15.0, 10.0, 5.0])
    ax_lo = C.Axis(lo, [4e-3, 3e-3, 2e-3, 1e-3, 0.0])
    rs = ink[l1 - 40: l1 + 5, c_hi:].sum(axis=1)
    xrow = l1 - 40 + int(np.argmax(rs))
    xr = [r for r in range(l1 - 40, l1 + 5) if rs[r - (l1 - 40)] >= 0.9 * rs.max()]
    xt = [t[0] for t in C.ticks_on_horizontal(image, min(xr), max(xr), "out", 15, c_hi + 10, W, 110, 12)]
    if len(xt) != 7:
        raise RuntimeError(f"expected 7 x ticks, found {xt} (x axis at row {xrow})")
    ax_x = C.Axis(xt, [250, 500, 750, 1000, 1250, 1500, 1750])
    return ax_x, ax_up, ax_lo, (c_hi + 1, u0, W, u1), (c_hi + 1, l0, W, min(xr))


def read(image, at, which):
    ax_x, ax_up, ax_lo, box_up, box_lo = _calibrate(image)
    if which == "linked":
        return K.read_traced(image, at, ax_x, ax_up, box_up, ORANGE, 60, 1000, pick="0.5", max_gap=20)
    return K.read_traced(image, at, ax_x, ax_lo, box_lo, BLUE, 60, 1000, pick="0.5", max_gap=20)
