"""Fig. 2, middle trace (PDF p. 7): the BVP model (a = 0.7, b = 0.8, c = 3) for z = -0.4, the
curve labelled "z = -0.4", plotted against t; rendered at 600 dpi.

Everything comes from the image:
- ink: gray < 128;
- the vertical axis: the longest vertical ink line in the left part of the crop; the middle
  trace's ticks are the short horizontal strokes leaving it to the right (ink in 12 or more of
  the 30 columns right of the line); the upper three are matched, top to bottom, to the printed
  labels 2, 0, -2 (the lower ticks belong to the van der Pol trace below, which has no labels);
- the time axis: the lowest band of rows more than 40% dark; its ticks hang below it (ink in 16
  or more of the 20 rows below); they are regularly spaced and the labels 0, 200, 400 sit under
  the 1st, 3rd and 5th, so the ticks are 0, 100, ..., 100(n-1); both axes are fitted by straight
  lines and their largest misfits widen every interval;
- the trace: columns right of the vertical axis line (+16 px), rows between the 2 and -2 ticks
  widened by 60 px; the largest connected ink component there;
- at each t asked, the trace's rows in the column (+-1) form one run; its centre is the value.
  Interval: |run - line width|/2 + 1.5 px, plus the y misfit, plus the local slope times the x
  misfit. A run taller than 4 line widths is a near-vertical stroke and is not read.
"""

import numpy as np
from scipy import ndimage


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _fit(p, v):
    p, v = np.asarray(p, float), np.asarray(v, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - (a + b * p)) / b)))
    return a, b, max(mis, 0.5)


def calibrate(image):
    g = image[..., :3].astype(float).mean(axis=2)
    ink = g < 128
    H, W = ink.shape
    # vertical axis line
    colsum = ink.sum(axis=0)
    left = int(np.argmax(colsum[: W // 3]))
    line = [c for c in range(max(left - 20, 0), left + 20) if colsum[c] > 0.6 * colsum[left]]
    c_l, c_r = min(line), max(line)
    leftside = ink[:, c_l - 40: c_l - 2].sum(axis=1)
    yt = [(a + b - 1) / 2.0 for a, b in _runs(leftside >= 12)]
    if len(yt) < 3:
        raise RuntimeError(f"y ticks {yt}")
    yt = yt[:3]
    ya, yb, ymis = _fit(yt, [2.0, 0.0, -2.0])
    # time axis
    band = [r for r in range(H) if ink[r].mean() > 0.4]
    ax = _runs(np.isin(np.arange(H), band))[-1]
    below = ink[ax[1]: ax[1] + 20].sum(axis=0)
    xt = [(a + b - 1) / 2.0 for a, b in _runs(below >= 16)]
    sp = np.diff(xt)
    if len(xt) < 4 or sp.max() > 1.05 * sp.min():
        raise RuntimeError(f"time ticks {xt}")
    xa, xb, xmis = _fit(xt, [100.0 * i for i in range(len(xt))])
    return dict(ink=ink, c_r=c_r, yt=yt, ya=ya, yb=yb, ymis=ymis, xt=xt, xa=xa, xb=xb, xmis=xmis)


def _col_runs(m, c):
    rows = np.flatnonzero(m[:, max(c - 1, 0): c + 2].any(axis=1))
    if not len(rows):
        return []
    return _runs(np.isin(np.arange(m.shape[0]), rows))


def read(image, at):
    cal = calibrate(image)
    ink = cal["ink"].copy()
    ink[:, : cal["c_r"] + 16] = False
    r0, r1 = int(cal["yt"][0]) - 60, int(cal["yt"][2]) + 60
    ink[:r0] = False
    ink[r1:] = False
    lab, n = ndimage.label(ink)
    sizes = ndimage.sum(ink, lab, range(1, n + 1))
    m = lab == (int(np.argmax(sizes)) + 1)
    cs = np.flatnonzero(m.any(axis=0))
    c_first, c_last = int(cs.min()), int(cs.max())
    hs = []
    for c in range(c_first + 5, c_last - 5, 5):
        rr = _col_runs(m, c)
        if len(rr) == 1 and rr[0][1] - rr[0][0] < 40:
            hs.append(rr[0][1] - rr[0][0])
    lw = float(np.median(hs))
    out = []
    for t in at:
        t = float(t)
        col = (t - cal["xa"]) / cal["xb"]
        c = int(round(col))
        if c < c_first or c > c_last:
            out.append({"x": t, "y": None, "note": "outside the drawn trace"})
            continue
        runs = _col_runs(m, c)
        if len(runs) != 1:
            out.append({"x": t, "y": None, "note": f"{len(runs)} runs of the trace in the column"})
            continue
        a, b = runs[0]
        if b - a > 4 * lw:
            out.append({"x": t, "y": None, "note": f"run {b - a} px: a near-vertical stroke"})
            continue
        row = (a + b - 1) / 2.0
        nb = []
        for kk in (c - 8, c + 8):
            r2 = _col_runs(m, kk)
            if len(r2) == 1:
                nb.append((r2[0][0] + r2[0][1] - 1) / 2.0)
        slope = abs(nb[1] - nb[0]) / 16.0 if len(nb) == 2 else 0.0
        e = abs(lw - (b - a)) / 2.0 + 1.5 + cal["ymis"] + slope * cal["xmis"]
        y = cal["ya"] + cal["yb"] * row
        lo, hi = cal["ya"] + cal["yb"] * (row + e), cal["ya"] + cal["yb"] * (row - e)
        out.append({"x": t, "y": y, "lo": min(lo, hi), "hi": max(lo, hi), "px": [col, row],
                    "px_lo": row - e, "px_hi": row + e,
                    "note": f"run {b - a} px; line {lw:.0f} px; misfit x {cal['xmis']:.1f}, y {cal['ymis']:.1f} px"})
    return out
