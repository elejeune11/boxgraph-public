"""Shared reading code for the last panel of Fig. 2 (PDF p. 3): baseline wave speed against arterial
diameter, one grey line per age (25, 35, ..., 75 yr, darkest = 25), with a legend box at the right.

Calibration, all from the image: the bottom and left spines are the lowest and leftmost bands of long
dark rows and columns (grey < 128). The x ticks are short dark runs (8-60 px) standing up from the
bottom spine; the label 0 sits on the left spine, which is used for it. The y ticks are short runs
standing right from the left spine. Ticks are matched in order to the printed labels (x 0-45 by 5,
y 6-14 by 2) and fitted by a straight line; the largest misfit is reported and added to every interval.

Curves: ink is any pixel darker than grey 215 inside the box (more than 8 px from the spines, tick
marks removed: 35 px from the spine, since the 25-yr line runs only ~55 px above the bottom spine) and left of the legend box (the leftmost long dark column right of the plot middle).
Over the flat part of the curves (diameters of 10 mm and more) every column crosses the six lines
one above the other in the order of their ages, the oldest (fastest) on top, as the legend lists them.
In the reading column the runs of ink are taken from the top; the spec's index picks one (0 = 75 yr,
5 = 25 yr). If the column does not hold exactly six runs, the value is not read. The value is the
run's centre, +/- (2 px + the y misfit + 1 px).
"""

import numpy as np


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _band(counts, last):
    idx = np.flatnonzero(counts > 0.6 * counts.max())
    best = int(idx.max()) if last else int(idx.min())
    lo = hi = best
    while lo - 1 in idx:
        lo -= 1
    while hi + 1 in idx:
        hi += 1
    return lo, hi


def _groups(pos):
    out, cur = [], []
    for p in sorted(pos) + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= 14:
                out.append((cur[0] + cur[-1]) / 2.0)
            cur = []
        if p is not None:
            cur.append(p)
    return out


def _fit(pix, labels, what):
    if len(pix) != len(labels):
        raise ValueError(f"{what}: found {len(pix)} ticks at {[round(p) for p in pix]}, expected {len(labels)}")
    p, v = np.array(pix, float), np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    return float(a), float(b), float(np.max(np.abs((v - a) / b - p)))


def read_spec(image, at, spec):
    g = image[..., :3].astype(float).mean(axis=2)
    dark = g < 128
    r0, r1 = _band(dark.sum(axis=1), True)
    c0, c1 = _band(dark.sum(axis=0), False)
    bottom, left = r0, c1 + 1
    right = max(b for a, b in _runs(dark[(r0 + r1) // 2]) if a <= left + 2)
    top = min(a for a, b in _runs(dark[:, (c0 + c1) // 2]) if b >= bottom - 2)
    xc = [c for c in range(left + 3, right) if 8 <= next((n for n in range(80) if not dark[bottom - 1 - n, c]), 80) <= 60]
    yc = [r for r in range(top, bottom - 3) if 8 <= next((n for n in range(80) if not dark[r, left + n]), 80) <= 60]
    xt = [left - 0.5] + _groups(xc)
    yt = _groups(yc)
    xa, xb, xm = _fit(xt, spec["x"], "x axis")
    ya, yb, ym = _fit(sorted(yt), sorted(spec["y"], reverse=True), "y axis")
    # legend box: long dark columns right of the middle of the plot
    colrun = np.array([max([b - a for a, b in _runs(dark[top:bottom, c])] or [0]) for c in range(g.shape[1])])
    mid = (left + right) // 2
    leg = [c for c in range(mid, right) if colrun[c] > 0.3 * (bottom - top)]
    legend_left = min(leg) - 8 if leg else right
    ink = g < 215
    m = np.zeros_like(ink)
    m[top:bottom - 8, left + 8:legend_left] = True
    ink &= m
    for x in xt[1:]:
        ink[bottom - 35:bottom, int(x) - 6:int(x) + 7] = False
    for y in yt:
        ink[int(y) - 6:int(y) + 7, left:left + 35] = False
    out = []
    for x in at:
        c = int(round((x - xa) / xb))
        if c >= legend_left or c <= left + 8:
            out.append({"x": x, "y": None, "note": "outside the plot area left of the legend"})
            continue
        rs = [r for r in _runs(ink[:, c]) if r[1] - r[0] >= 3]
        if len(rs) != 6:
            out.append({"x": x, "y": None, "note": f"{len(rs)} lines in this column, not 6"})
            continue
        a, b = rs[spec["index"]]
        yc_ = (a + b - 1) / 2.0
        pad = 2.0 + ym + 1.0
        lo, hi = yc_ - pad, yc_ + pad
        v1, v2 = ya + yb * lo, ya + yb * hi
        out.append({"x": x, "y": float(ya + yb * yc_), "lo": float(min(v1, v2)), "hi": float(max(v1, v2)),
                    "px": [float(c), float(yc_)], "px_lo": float(lo), "px_hi": float(hi),
                    "note": f"line {spec['index'] + 1} of 6 from the top (run {a}-{b}); x misfit {xm:.1f} px, y misfit {ym:.1f} px"})
    return out
