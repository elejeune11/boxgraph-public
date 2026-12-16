"""Figs. 9 and 14 (relative rate constants against V2): L-shaped axes and four marker kinds.

Calibration, all from the image: the x axis is the darkest long row, the y axis the darkest
long column; x ticks stand up from the x axis and the tallest of them is the 0 mV tick (it is
drawn longer on the page); y ticks stand right of the y axis. The x axis row is ordinate 0.
A reading supplies only the label step (10 mV per x tick, 1 per y tick) and the largest
labelled y tick.

Markers are located near seeds (rough pixel positions in the crop) by the kind of mark:
open circle (centre of its white hole), filled dot (ink left after an opening that removes
thin strokes), X (both diagonals inked) and + (the crossing of a vertical and a horizontal
stroke). Where marks of different series overlap the interval is widened by `extra` px.
"""
import importlib.util
import math
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
C = H.C


def _band(sums, centre, frac=0.5, reach=30):
    b = [i for i in range(max(0, centre - reach), min(len(sums), centre + reach + 1)) if sums[i] > frac * sums[centre]]
    return min(b), max(b)


def setup(image, y_top_label, tick=25):
    fr = C.Frame(image)
    d = fr.dark
    rows, cols = d.sum(axis=1), d.sum(axis=0)
    ar, ac = int(np.argmax(rows)), int(np.argmax(cols))
    r0, r1 = _band(rows, ar)
    c0, c1 = _band(cols, ac)
    # x ticks: columns inked for `tick` px above the axis band; height of each tick group
    xt = [c for c in range(c1 + 20, fr.W) if d[r0 - tick:r0, c].all()]
    groups = [g for g in C.group(xt) if len(g) <= 40]
    heights = []
    for g in groups:
        c = int(round(np.mean(g)))
        h = 0
        while r0 - h - 1 >= 0 and d[r0 - h - 1, c - 2:c + 3].any():
            h += 1
        heights.append(h)
    xg = [float(np.mean(g)) for g in groups]
    zero = xg[int(np.argmax(heights))]
    step = float(np.median(np.diff(sorted(xg))))
    xp, xk = C.regular(xg, zero, step)
    ax, bx, misx = C.fit(xp, xk * 10.0)
    # y ticks right of the y axis
    yt = [r for r in range(0, r0 - 20) if d[r, c1 + 1:c1 + 1 + tick].all()]
    yg = [float(np.mean(g)) for g in C.group(yt) if len(g) <= 40]
    axis_r = 0.5 * (r0 + r1 + 1)
    ystep = float(np.median(np.diff(sorted(yg + [axis_r]))))
    yp, yk = C.regular(yg + [axis_r], axis_r, -ystep)
    m = (yk >= 0) & (yk <= y_top_label)
    yp, yk = yp[m], yk[m]
    ay, by, misy = C.fit(yp, yk * 1.0)
    cal = {"ax": ax, "bx": bx, "misx": misx, "ay": ay, "by": by, "misy": misy,
           "xticks": list(zip(xp.tolist(), (xk * 10).tolist())), "yticks": list(zip(yp.tolist(), yk.tolist())),
           "axis": (r0, r1, c0, c1)}
    return fr, cal


def plus_centre(fr, seed, win, arm):
    """The crossing of a + : the column with the longest vertical ink run and the row with the
    longest horizontal ink run near the seed (each at least `arm` px long)."""
    d = fr.dark
    c0, r0 = int(round(seed[0])), int(round(seed[1]))
    best_c, best_r = None, None
    for c in range(c0 - win, c0 + win + 1):
        col = d[r0 - win:r0 + win + 1, c]
        n = max((len(g) for g in C.group(list(np.nonzero(col)[0]))), default=0)
        if best_c is None or n > best_c[0]:
            best_c = (n, c)
    for r in range(r0 - win, r0 + win + 1):
        row = d[r, c0 - win:c0 + win + 1]
        n = max((len(g) for g in C.group(list(np.nonzero(row)[0]))), default=0)
        if best_r is None or n > best_r[0]:
            best_r = (n, r)
    if best_c[0] < arm or best_r[0] < arm:
        return None
    # centre of the stroke widths
    cs = [c for c in range(best_c[1] - 15, best_c[1] + 16)
          if max((len(g) for g in C.group(list(np.nonzero(d[r0 - win:r0 + win + 1, c])[0]))), default=0) >= 0.8 * best_c[0]]
    rs = [r for r in range(best_r[1] - 15, best_r[1] + 16)
          if max((len(g) for g in C.group(list(np.nonzero(d[r, c0 - win:c0 + win + 1])[0]))), default=0) >= 0.8 * best_r[0]]
    return float(np.mean(cs)) + 0.5, float(np.mean(rs)) + 0.5


def read_series(image, y_top_label, marks, sizes):
    """marks: [(kind, (col, row), extra_px, note)]; sizes: {'circle': (dmin, dmax), 'dot': rad,
    'cross': arm, 'plus': arm}."""
    fr, cal = setup(image, y_top_label)
    score = None
    out = []
    for m in marks:
        kind, seed, extra, note = m[:4]
        got = None
        if kind == "circle":
            g = H.refine_circle(fr, seed, int(sizes["circle"][1]), *sizes["circle"])
            got = g[:2] if g else None
        elif kind == "dot":
            rad = m[4] if len(m) > 4 else sizes["dot"]  # a smaller dot than the rest
            got = H.refine_dot(fr, seed, int(3 * rad), rad)
        elif kind == "cross":
            if score is None:
                score = H.diag_score(fr, sizes["cross"])
            g = H.refine_cross(score, seed, int(sizes["cross"]))
            got = g[:2]
        elif kind == "plus":
            got = plus_centre(fr, seed, int(1.5 * sizes["plus"]), sizes["plus"])
        if got is None or math.hypot(got[0] - seed[0], got[1] - seed[1]) > 40:
            out.append({"x": None, "y": None, "note": "%s: %s not found near the seed" % (note, kind)})
            continue
        out.append(H.point(cal, got[0], got[1], 4.0 + extra, "%s %s" % (kind, note)))
    return H.finish(fr, [o for o in out if o.get("x") is not None])
