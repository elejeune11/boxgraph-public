"""Fig. 7F (p. 11): steady-state fI curves 1-5, markers at 0, 3 and 6 nA (vector figure).

Calibration (see _cal.py). Dark ink is gray < 128. The bottom axis is the lowest long dark row.
Its ticks point down and form one evenly spaced sequence (step 1 nA); the long (major) ticks carry
the printed labels 0, 3 and 6; the x axis is fitted to all its ticks. The y axis is
broken: along the left axis column the dark rows form two segments. Ticks point left. The upper
segment is fitted to its major ticks 45, 40 and the minors between them (step 1 Hz), the lower
segment to 10, 5, 0 and its minors (step 1 Hz), each on its own.

Markers: for each x position, the bands of rows with dark ink within +-32 px of its column (see
markers()). Their order from the top, seen in the image, identifies the
curves: upper segment 1 then 2 at every current; lower segment at 0 nA one merged blob (curves 3
and 5 overlap) above 4; at 3 nA 5, 3, 4; at 6 nA 3, 4, 5. A marker's value is its bounding-box
centre. In the merged blob at 0 nA, the circle (5) is the bottom of the blob minus the circle's
half height measured on the free circle at 3 nA, and the asterisk (3) is the top of the blob plus
the asterisk's half height measured at 3 nA. 95% interval: a quarter of the marker height added in
quadrature to the calibration misfit (half the marker height for the two markers of the merged
blob).
"""
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cal as C  # noqa: E402
from _f8b import segments  # noqa: E402

ORDER = {0: ([1, 2], ["35", 4]), 3: ([1, 2], [5, 3, 4]), 6: ([1, 2], [3, 4, 5])}


def calibrate(image):
    g = C.gray(image)
    d = g < 128
    bot = C.lines(d, 0, 0.5)[-1]
    left = C.lines(d, 1, 0.2)[0]
    colmask = d[:, left[0]:left[1] + 1].any(axis=1)
    segs = sorted(s for s in segments(colmask) if s[1] - s[0] > 300)
    upper, lower = segs[0], segs[-1]
    xt = C.ticks(d, bot[0], bot[1], (left[1] + 3, d.shape[1] - 5), +1, "h", lmin=8, lmax=80)
    xa, _ = C.axis_from_all(xt, [0.0, 3.0, 6.0], 1.0)
    yt_up = C.ticks(d, left[0], left[1], (upper[0] + 2, upper[1] - 2), -1, "v", lmin=8, lmax=60)
    yt_lo = C.ticks(d, left[0], left[1], (lower[0] + 2, lower[1] - 2), -1, "v", lmin=8, lmax=60)
    ya_up, _ = C.axis_from_all(yt_up, [45.0, 40.0], -1.0)
    ya_lo, _ = C.axis_from_all(yt_lo, [10.0, 5.0, 0.0], -1.0)
    return d, xa, ya_up, ya_lo, upper, lower, bot


def markers(d, col, rows, bot, w=32):
    """Markers in the column at `col`: bands of consecutive rows (gaps of up to 2 px bridged) that
    have dark ink within +-w px of the column, at least 40 px tall (markers are 60-80 px; a
    shorter band is the apex where two lines meet below a marker), centred within the axis
    segment `rows`. A line meeting a marker inside the window lengthens its band by up to ~15 px;
    the interval (a quarter of the band) covers the shift of its centre. A marker's outline keeps every row of it dark inside the window, while the
    rows between two markers are blank there (the lines meet the markers from the sides)."""
    c0, c1 = int(round(col - w)), int(round(col + w))
    any_dark = d[:bot[0] - 2, c0:c1 + 1].any(axis=1)
    out = []
    for r0, r1 in segments(any_dark):
        if r1 - r0 + 1 < 40 or not (rows[0] - 40 <= (r0 + r1) / 2 <= rows[1] + 40):
            continue
        out.append((r0, r1, float(col)))
    return sorted(out)


def read_curve(image, at, which):
    d, xa, ya_up, ya_lo, upper, lower, bot = calibrate(image)
    found = {}
    for x in (0, 3, 6):
        col = xa.pix(x)
        up = markers(d, col, upper, bot)
        lo = markers(d, col, lower, bot)
        found[x] = (up, lo)
    circ_h = None
    ast_h = None
    lo3 = found[3][1]
    if len(lo3) == 3:
        circ_h = lo3[0][1] - lo3[0][0] + 1
        ast_h = lo3[1][1] - lo3[1][0] + 1
    out = []
    for xs in at:
        x = int(round(float(xs)))
        up, lo = found[x]
        o_up, o_lo = ORDER[x]
        if which in o_up:
            ms, ya, k = up, ya_up, o_up.index(which)
            if len(ms) != len(o_up):
                out.append({"x": float(xs), "y": None, "note": "%d markers in the upper segment" % len(ms)})
                continue
        else:
            ms, ya = lo, ya_lo
            if len(ms) != len(o_lo):
                out.append({"x": float(xs), "y": None, "note": "%d markers in the lower segment" % len(ms)})
                continue
            k = o_lo.index("35") if (x == 0 and which in (3, 5)) else o_lo.index(which)
        r0, r1, c = ms[k]
        h = r1 - r0 + 1
        if x == 0 and which in (3, 5):
            if circ_h is None:
                out.append({"x": float(xs), "y": None, "note": "no free markers at 3 nA to size the merged blob"})
                continue
            r = (r1 - circ_h / 2) if which == 5 else (r0 + ast_h / 2)
            unc = h / 2
            note = "merged blob of curves 3 and 5 (%d px); %s from its %s edge" % (
                h, "circle" if which == 5 else "asterisk", "bottom" if which == 5 else "top")
        else:
            r = (r0 + r1) / 2
            unc = h / 4
            note = "marker %d px tall at column %.0f" % (h, c)
        y = ya.val(r)
        dy = np.hypot(unc, ya.misfit) * ya.per_px()
        out.append({"x": float(xs), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [float(c), float(r)], "note": note})
    return out
