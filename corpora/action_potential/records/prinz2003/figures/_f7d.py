"""Fig. 7D (p. 11): number of neurons of each activity type at 0, 3 and 6 nA, stacked bars (embedded
raster image).

Calibration (see _cal.py). Dark ink is gray < 110. The long dark columns are, from the left, the
left axis, the left and right outlines of the three bars, and the right axis. The bottom axis is
the lowest dark row band longer than 35% of the width. The left axis ticks point left and lie on
one grid of spacing the median gap between ticks (_hist.axis_by_spacing); only the ticks at 10^6
and 0 are drawn long, and they carry those printed labels, ten grid steps apart (0.1x10^6 per
tick; the labels 1.5x10^6 and 0.5x10^6 then fall on the 5th tick either side of 10^6, where they
are printed); the axis is fitted to all ticks.

Segments: inside each bar, in the 12 columns starting 8 px right of its left outline (clear of the
words printed inside the bars), each row is classed as white, gray or black by its nearest level
(255, 127, 0) and the classes are collapsed into runs, from the axis up: white (silent), black
(tonically active), gray (bursting), black (irregular plus the bar's top outline), then the white
page. A boundary is the row where the class changes (the median over the 12 columns). A segment's
count is the axis value at its upper boundary minus that at its lower one; the silent segment
starts at the axis value 0. The top outline of the bar is as thick as its side outlines (w, from
the outline columns); the bar's edge is taken at the middle of the outline, +-w/2. 95% interval:
each boundary +-(1 px + spread over the columns), and +-w/2 at the bar's top, added in quadrature
with the axis misfit at both ends.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cal as C  # noqa: E402
import _hist as H  # noqa: E402

TYPES = ["silent", "tonic", "bursting", "irregular"]
ORDER = "WKGK"


def calibrate(image):
    g = C.gray(image)
    d = g < 110
    v = C.lines(d, 1, 0.6)
    left, right = v[0], v[-1]
    outlines = v[1:-1]
    bars = [(outlines[2 * i], outlines[2 * i + 1]) for i in range(len(outlines) // 2)]
    bot = C.lines(d, 0, 0.35)[-1]
    yt = C.ticks(d, left[0], left[1], (3, bot[1] + 1), -1, "v", lmin=8, lmax=90)
    ya, _ = H.axis_by_spacing(yt, [1.0e6, 0.0], -0.1e6)
    return g, ya, bot, bars


def boundaries(g, c, bot):
    lev = np.array([255.0, 127.0, 0.0])
    cls = "WGK"
    runs = []
    r = bot[0] - 1
    while r > 0:
        k = cls[int(np.argmin(np.abs(lev - g[r, c])))]
        if runs and runs[-1][0] == k:
            runs[-1][2] = r
        else:
            runs.append([k, r, r])
        r -= 1
        if len(runs) > 12:
            break
    runs = [x for x in runs if x[1] - x[2] + 1 >= 3]      # drop anti-aliasing rows between runs
    merged = []
    for x in runs:
        if merged and merged[-1][0] == x[0]:
            merged[-1][2] = x[2]
        else:
            merged.append(list(x))
    seq = "".join(x[0] for x in merged[:5])
    if not seq.startswith(ORDER):
        return None
    # boundary rows (between rows): bottom of each run's upper neighbour
    return [merged[i][2] - 0.5 for i in range(4)]            # tops of W, K, G, K runs


def read_type(image, at, which):
    g, ya, bot, bars = calibrate(image)
    w = float(np.median([b[1] - b[0] + 1 for pair in bars for b in pair]))
    out = []
    for xs, (lo_out, hi_out) in zip(at, bars):
        cols = range(lo_out[1] + 8, lo_out[1] + 20)
        bs = [boundaries(g, c, bot) for c in cols]
        if any(b is None for b in bs):
            out.append({"x": float(xs), "y": None, "note": "segments not in the order silent, tonic, bursting, irregular"})
            continue
        tops = np.median(np.array(bs), axis=0)
        spread = (np.max(bs, axis=0) - np.min(bs, axis=0)) / 2 + 1.0
        tops[3] += w / 2                       # the bar's edge at the middle of its top outline
        spread[3] = np.hypot(spread[3], w / 2)
        i = TYPES.index(which)
        upper = tops[i]
        lower_val = 0.0 if i == 0 else ya.val(tops[i - 1])
        e_up = np.hypot(spread[i], ya.misfit) * ya.per_px()
        e_lo = (ya.misfit * ya.per_px()) if i == 0 else np.hypot(spread[i - 1], ya.misfit) * ya.per_px()
        y = ya.val(upper) - lower_val
        e = float(np.hypot(e_up, e_lo))
        c = float(np.mean(list(cols)))
        out.append({"x": float(xs), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                    "px": [c, float(upper)], "note": "boundary rows %s" % ", ".join("%.0f" % t for t in tops)})
    return out
