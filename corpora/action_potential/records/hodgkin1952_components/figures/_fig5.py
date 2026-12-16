"""Fig. 5 (p. 6), rendered at 1500 dpi: sodium conductance of axon 41 against time, open circles.

Calibration from the image: the y axis is the darkest column, with ticks standing to its
right (labels 0, 10, 20, 30, 40 mmho/cm2 from the bottom up); the time scale is the darkest
row (a separate bar below the plot), with ticks standing up from it (labels 0, 0.1, ... 0.6
msec from the left). Every open circle in the plot is found (a white hole in a dark ring);
circles left of the split column belong to both curves (the common rise and the baseline
before it); right of it, a circle above the dividing polyline (drawn by eye between the two
decays, in crop pixels) belongs to the upper curve (repolarized at 0.32 msec), one below it to
the lower curve (repolarized at 0.19 msec).
"""
import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C

SPLIT_COL = 2042
DIVIDE = [(2042, 1485), (2784, 1508), (3480, 1763), (4292, 1902)]
TICK = 30


def _band(sums, centre, frac=0.5, reach=30):
    b = [i for i in range(max(0, centre - reach), min(len(sums), centre + reach + 1)) if sums[i] > frac * sums[centre]]
    return min(b), max(b)


def _longest(v):
    """Length of the longest run of True in a 1-D boolean array."""
    if not v.any():
        return 0
    x = np.concatenate(([0], v.astype(np.int8), [0]))
    dx = np.diff(x)
    return int((np.nonzero(dx == -1)[0] - np.nonzero(dx == 1)[0]).max())


def setup(image):
    fr = C.Frame(image)
    d = fr.dark
    # the time bar is the row with the longest unbroken dark run (text rows are broken), the
    # y axis the column with the longest unbroken run
    rows = np.array([_longest(d[r]) for r in range(fr.H)], float)
    cols = np.array([_longest(d[:, c]) for c in range(fr.W)], float)
    ar, ac = int(np.argmax(rows)), int(np.argmax(cols))
    r0, r1 = _band(rows, ar)
    c0, c1 = _band(cols, ac)
    xt = [c for c in range(fr.W) if d[r0 - TICK:r0, c].all()]
    xg = sorted(float(np.mean(g)) for g in C.group(xt) if len(g) <= 40)
    xk = np.arange(len(xg)) * 0.1
    ax, bx, misx = C.fit(np.array(xg), xk)
    yt = [r for r in range(r0 - 60) if d[r, c1 + 1:c1 + 1 + TICK].all()]  # above the time bar
    yg = sorted((float(np.mean(g)) for g in C.group(yt) if len(g) <= 40), reverse=True)  # bottom first
    yk = np.arange(len(yg)) * 10.0
    ay, by, misy = C.fit(np.array(yg), yk)
    if len(xg) != 7 or len(yg) != 5:
        raise ValueError("ticks found: %d on time, %d on conductance %s" % (len(xg), len(yg), [round(v) for v in yg]))
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": misy,
           "xticks": list(zip(xg, xk.tolist())), "yticks": list(zip(yg, yk.tolist())), "ybar": (c0, c1), "xbar": (r0, r1)}
    return fr, cal


def _divide_row(c):
    xs, ys = zip(*DIVIDE)
    return float(np.interp(c, xs, ys))


def read_branch(image, branch):
    """branch: 'common' (left of the split), 'upper' or 'lower'."""
    fr, cal = setup(image)
    c1 = cal["ybar"][1]
    # only the plot: right of the y axis, above the time bar (its labels have holes too)
    # merge=15: only fragments of one hole are joined, not the holes of touching circles
    pts = C.open_circles(fr, 20, 90, box=(c1 + 40, 0, fr.W, cal["xbar"][0] - 150), merge=15)
    out = []
    for c, r, dia in sorted(pts):
        cc, rr = fr.back(c, r)  # the split and dividing line are given in crop pixels
        if cc < SPLIT_COL:
            b = "common"
        else:
            b = "upper" if rr < _divide_row(cc) else "lower"
        if b != branch:
            continue
        out.append(H.point(cal, c, r, 4.0, "open circle, %.0f px across (%s)" % (dia, b)))
    return H.finish(fr, out)
