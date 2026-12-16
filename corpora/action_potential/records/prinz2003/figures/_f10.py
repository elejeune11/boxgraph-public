"""Fig. 10 (p. 15): similarity matrix of the 9 pyloric pacemaker models, grey-coded number of
identical conductances (legend 8 = white ... 2 = black); one reading per matrix row.

Frame: the matrix has a black frame; its edges are the dark (gray < 60) row and column bands longer
than 60% of the image. The interior is divided into 9 x 9 equal cells (rows and columns: the models
in the order of the table on the left of the figure). Legend: right of the frame, the column of
grey swatches; along its vertical centre line the runs of non-white gray (< 245), each at least
60 px long, are the swatches 7, 6, 5, 4, 3, 2 from the top (the printed labels; 8 is printed above
them on the white page: white). A swatch's level is the median gray of its run, away from its
printed digit (the left quarter of the swatch). A cell's gray is the median over its central half;
its value is the legend label of the nearest level. 95% interval: +-0.5 (one level) when the
nearest level is at most a third of the way to the next one, otherwise it spans both levels.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _cal as C  # noqa: E402


def calibrate(image):
    g = C.gray(image)
    d = g < 60
    hb = C.lines(d, 0, 0.6)
    vb = C.lines(d, 1, 0.6)
    top, bot = hb[0][1] + 1, hb[-1][0]
    left, right = vb[0][1] + 1, vb[-1][0]
    # legend swatches, right of the frame
    lx0 = vb[-1][1] + 1
    cols = np.where((g[top:bot, lx0:] < 245).sum(axis=0) > 300)[0] + lx0
    c0, c1 = int(cols.min()), int(cols.max())
    cx = int(round(c0 + (c1 - c0) / 8))          # left part of the swatches, clear of the digits
    col = g[:, cx]
    runs, start = [], None
    for r in range(len(col) + 1):
        dark = r < len(col) and col[r] < 245
        if dark and start is None:
            start = r
        elif not dark and start is not None:
            if r - start >= 60:
                runs.append((start, r))
            start = None
    # consecutive swatches touch: split a long run by gray changes
    levels = []
    for a, b in runs:
        seg = col[a:b]
        cuts = [a] + [a + i for i in range(1, len(seg)) if abs(seg[i] - seg[i - 1]) > 12] + [b]
        for u, v in zip(cuts[:-1], cuts[1:]):
            if v - u >= 60:
                levels.append(float(np.median(g[u + 10:v - 10, c0 + 5:cx + 5])))
    if len(levels) != 6:
        raise ValueError("found %d legend levels" % len(levels))
    legend = [(255.0, 8)] + list(zip(levels, [7, 6, 5, 4, 3, 2]))
    return g, (top, bot, left, right), legend


def read_row(image, at, row):
    g, (top, bot, left, right), legend = calibrate(image)
    ch, cw = (bot - top) / 9, (right - left) / 9
    r0 = top + (row - 1 + 0.25) * ch
    r1 = top + (row - 1 + 0.75) * ch
    out = []
    for xs in at:
        j = int(round(float(xs)))
        c0 = left + (j - 1 + 0.25) * cw
        c1 = left + (j - 1 + 0.75) * cw
        v = float(np.median(g[int(r0):int(r1), int(c0):int(c1)]))
        dist = sorted((abs(v - lv), lab) for lv, lab in legend)
        (d0, lab0), (d1, lab1) = dist[0], dist[1]
        if d0 <= d1 / 3:
            lo, hi = lab0 - 0.5, lab0 + 0.5
        else:
            lo, hi = min(lab0, lab1) - 0.5, max(lab0, lab1) + 0.5
        out.append({"x": float(j), "y": float(lab0), "lo": float(lo), "hi": float(hi),
                    "px": [float((c0 + c1) / 2), float((r0 + r1) / 2)],
                    "note": "cell gray %.0f; legend levels %s" % (v, ", ".join("%d:%.0f" % (lb, lv) for lv, lb in legend))})
    return out
