"""Fig. 8B (p. 13): example PRCs 1-4 of regular bursters, markers at the 10 simulated phases.

Calibration (see _cal.py). Dark ink is gray < 110. x: the bottom axis line is the lowest long
dark row; its ticks point down; majors 0.0, 0.2, ..., 1.0 and minors between them form one evenly
spaced sequence of step 0.1. y: the axis is broken. The left axis column is the leftmost long dark
column; along it the dark rows form two segments (upper, lower) separated by the break. Ticks point
left. The lower segment is fitted to its major ticks 1.0, 0.5, 0.0, -0.5 and the minors between
them (step 0.1); the upper segment to 103.5, 103.0 and its minors (step 0.1), each segment on its
own.

Markers: an opening of the dark mask with a 15 x 15 square removes the connecting lines (8-9 px)
and the axis lines, and keeps the markers (about 25-30 px). Each remaining blob's centre is the
middle of its bounding box (for a triangle this is the plotted point, not its centroid). A blob is
assigned to the nearest tick-phase (0.0, 0.1, ..., 0.9) if within 15 px of it. PRC 1 is the blob in
the upper segment; in the lower segment the three blobs at each phase are, from the top, PRC 2,
PRC 3 and PRC 4 (their order does not change over the panel). 95% interval in y: a quarter of the
marker height added in quadrature to the calibration misfit.
"""
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cal as C  # noqa: E402


def segments(col):
    """Runs of True in a boolean column, bridging gaps of up to 3 px."""
    out = []
    s = None
    last = None
    for i, v in enumerate(list(col) + [False] * 5):
        if v:
            if s is None:
                s = i
            last = i
        elif s is not None and i - last > 3:
            out.append((s, last))
            s = None
    return out


def calibrate(image):
    g = C.gray(image)
    d = g < 110
    h = C.lines(d, 0, 0.5)
    bot = h[-1]
    v = C.lines(d, 1, 0.3)
    left = v[0]
    right = v[-1]
    xt = C.ticks(d, bot[0], bot[1], (left[0] - 10, right[1] + 10), +1, "h")
    xa, _ = C.axis_from_all(xt, [0.0, 0.2, 0.4, 0.6, 0.8, 1.0], 0.1)
    # axis segments along the left axis column
    colmask = d[:, left[0]:left[1] + 1].all(axis=1)
    segs = [s for s in segments(colmask) if s[1] - s[0] > 150]
    segs.sort()
    upper, lower = segs[0], segs[-1]
    yt_up = C.ticks(d, left[0], left[1], (upper[0] + 2, upper[1] - 2), -1, "v")
    yt_lo = C.ticks(d, left[0], left[1], (lower[0] + 2, lower[1] - 2), -1, "v")
    ya_up, _ = C.axis_from_all(yt_up, [103.5, 103.0], -0.1)
    ya_lo, _ = C.axis_from_all(yt_lo, [1.0, 0.5, 0.0, -0.5], -0.1)
    return g, d, xa, ya_up, ya_lo, upper, lower, (left[1] + 1, bot[0])


def read_prc(image, at, which):
    g, d, xa, ya_up, ya_lo, upper, lower, (c0, rbot) = calibrate(image)
    sq = np.ones((15, 15), bool)
    blobs = ndi.binary_opening(d, structure=sq)
    lab, n = ndi.label(blobs)
    found = []
    for k, sl in enumerate(ndi.find_objects(lab), 1):
        r0, r1 = sl[0].start, sl[0].stop - 1
        cc0, cc1 = sl[1].start, sl[1].stop - 1
        if r1 >= rbot - 2 or (r1 - r0) > 45 or (cc1 - cc0) > 45:
            continue
        found.append(((r0 + r1) / 2, (cc0 + cc1) / 2, r1 - r0 + 1))
    out = []
    for x in at:
        cx = xa.pix(x)
        here = [f for f in found if abs(f[1] - cx) <= 15]
        up = [f for f in here if upper[0] - 20 <= f[0] <= upper[1] + 20]
        lo = sorted([f for f in here if lower[0] - 20 <= f[0] <= lower[1] + 20])
        if which == 1:
            pick, ya = (up[0] if len(up) == 1 else None), ya_up
            why = "%d markers in the upper segment" % len(up)
        else:
            pick = lo[which - 2] if len(lo) == 3 else None
            ya = ya_lo
            why = "%d markers in the lower segment at this phase" % len(lo)
        if pick is None:
            out.append({"x": x, "y": None, "note": why})
            continue
        r, c, hgt = pick
        y = ya.val(r)
        dy = np.hypot(hgt / 4, ya.misfit) * ya.per_px()
        out.append({"x": x, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(c), float(r)],
                    "note": "marker %d px tall; column %.1f vs tick %.1f" % (hgt, c, cx)})
    return out
