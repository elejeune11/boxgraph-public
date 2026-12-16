"""Fig. 4C insets (p. 7): percentage of slow or fast spikers at each grid value of one maximal
conductance; six bars per inset (embedded raster images, coarse pixels).

Calibration (see _cal.py). Dark ink is gray < 110 (the gray top edge of the frame is not dark).
The bottom axis is the lowest long dark row band; the left axis is the leftmost long dark column
band and the right frame edge the rightmost. The y ticks point left; ticks at 0, 10, ..., 100 form
one evenly spaced sequence; when all eleven are found, the top one carries the printed label 100
and the bottom one 0, otherwise the longer ticks carry the printed labels 100, 50 and 0; the axis
is fitted to all ticks (misfit: largest residual, >= 0.5 px).

Bars: the six categories (the conductance values printed above the bars, in order) take equal
slots across the frame, the k-th centred at left + (k + 1/2) (right - left) / 6 (the bars sit
centred in their slots). A bar's height is read in the columns near its two edges, at +-`edge`
px from the slot centre (clear of the white value labels printed inside tall bars): the fill is
followed up from the axis line (gaps of up to 2 px bridged) and its top is the median over those
columns. 95% interval: the spread of the tops plus one source pixel of the embedded image (found
as the smallest step in the bars' left edge positions is not attempted: taken as `src_px`) added
in quadrature to the calibration misfit. A slot with no fill above the axis reads 0.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cal as C  # noqa: E402


def calibrate(image):
    g = C.gray(image)
    d = g < 110
    bot = C.lines(d, 0, 0.5)[-1]
    vs = C.lines(d, 1, 0.5)
    left, right = vs[0], vs[-1]
    yt = C.ticks(d, left[0], left[1], (3, bot[1] + 1), -1, "v", lmin=6, lmax=60, wmax=20)
    pos = sorted(c for c, _, _ in yt)
    gaps = np.diff(pos)
    sub = list(enumerate(pos))
    # the embedded raster puts ticks on a coarse pixel grid: spacings vary by up to a source pixel
    if len(pos) == 11 and np.all(np.abs(gaps - np.median(gaps)) < 0.3 * np.median(gaps)):
        # all eleven ticks 100, 90, ..., 0 found: the top one is 100 (where the frame's top edge is
        # black, the 100 and 0 ticks are only as long as the minors, so majors cannot be told by length)
        ya = C.Axis([(p, 100.0 - 10.0 * m) for m, p in sub])
    else:
        ya, _ = C.axis_from_all(yt, [100.0, 50.0, 0.0], -10.0)
    return d, ya, bot, left, right


def read_inset(image, at, edge=88, band=6, src_px=8):
    d, ya, bot, left, right = calibrate(image)
    x0, x1 = left[1] + 1, right[0]
    W = (x1 - x0) / len(at)
    out = []
    for k, xs in enumerate(at):
        c = x0 + (k + 0.5) * W
        cols = [int(round(c + s * (edge + j))) for s in (-1, 1) for j in range(band)]
        tops = []
        for cc in cols:
            r = bot[0] - 1
            last, gap = None, 0
            while r > 0:
                if d[r, cc]:
                    last, gap = r, 0
                else:
                    gap += 1
                    if gap > 2:
                        break
                r -= 1
            tops.append(last)
        if all(t is None for t in tops):
            dy = (src_px + ya.misfit) * ya.per_px()
            out.append({"x": float(xs), "y": 0.0, "lo": -dy, "hi": dy, "px": [float(c), float(bot[0])],
                        "note": "no bar in slot %d" % (k + 1)})
            continue
        if any(t is None for t in tops):
            out.append({"x": float(xs), "y": None, "note": "bar edge not found in some columns of slot %d" % (k + 1)})
            continue
        top = float(np.median(tops)) - 0.5
        e = float(np.hypot((max(tops) - min(tops)) / 2 + src_px, ya.misfit))
        y = ya.val(top)
        out.append({"x": float(xs), "y": float(y), "lo": float(ya.val(top + e)), "hi": float(ya.val(top - e)),
                    "px": [float(c), top], "px_lo": top - e, "px_hi": top + e,
                    "note": "slot %d, bar top at rows %d-%d" % (k + 1, min(tops), max(tops))})
    return out
