"""Shared reading code for Fig. 1C of Hoshi, Zagotta & Aldrich (1990): the open-duration tail
distributions of ShB channels before (a, control) and after (b) trypsin.

The panel is a scan of two black lines on a left y axis (ticks pointing left, labelled 0, 0.5,
1.0) and a bottom x axis (ticks pointing down, labelled 0, 5, 10 ms). Curve b (after trypsin)
lies above curve a everywhere; both start together at the top left.

Calibration, from the image only:
- ink is every pixel darker than halfway between the paper and the darkest ink;
- the y axis is the band of columns, in the left third, whose ink count is at least 80% of the
  largest there; the x axis the band of rows, in the bottom third, likewise;
- y ticks are rows where an ink run of tick length (between 1 and 8 axis-line widths) leaves
  the axis band to the left; x ticks are columns where such a run leaves the x axis band
  downwards; consecutive positions are grouped into one tick, the evenly spaced subset is
  kept when there are more than labels, and they are matched in order to the printed labels
  (bottom to top, left to right). Each axis is a straight-line fit; its largest misfit in
  pixels widens every interval.

Reading a curve at x:
- the column at x is cut to the plot interior (right of the y axis band, above the x axis
  band, and below the top tick less a margin); its ink runs taller than half a line width are
  the curves;
- two or more runs: curve b is the topmost run and curve a the lowest;
- one run: if it touches the x axis band it is curve a lying on the axis (curve b then is the
  run only if it is clear of the axis); otherwise both curves pass through it: where it is
  taller than 1.5 line widths, b is its top edge plus half a line and a its bottom edge less
  half a line, else both are its centre;
- curve a on the x axis is read as half a line above the axis, its interval from the axis to a
  full line above it;
- the value is the centre of the chosen run (or the edge estimate above); its 95% interval is
  half the run's height plus half a pixel plus the y misfit, and the x misfit times the local
  slope is not added (the reading is a column, its x is exact to the misfit only).
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from boxgraph import digitize as D


def _groups(idx, gap=1):
    out, cur = [], []
    for p in list(idx) + [None]:
        if cur and (p is None or p - cur[-1] > gap):
            out.append((cur[0], cur[-1]))
            cur = []
        if p is not None:
            cur.append(p)
    return out


def _band(counts, lo, hi):
    seg = counts[lo:hi]
    m = seg.max()
    idx = [i + lo for i in np.where(seg >= 0.8 * m)[0]]
    g = max(_groups(idx, gap=2), key=lambda t: t[1] - t[0])
    return g


def _run_len(line, gap=2):
    k = 0
    while k < gap and k < len(line) and not line[k]:
        k += 1
    n = 0
    while k + n < len(line) and line[k + n]:
        n += 1
    return n


def calibrate(image, xlabels=("0", "5", "10"), ylabels=("0", "0.5", "1.0")):
    g = image[..., :3].astype(float).mean(axis=2)
    ink = g < D.dark_threshold(g)
    H, W = ink.shape
    yc0, yc1 = _band(ink.sum(axis=0), 0, W // 3)
    xr0, xr1 = _band(ink.sum(axis=1), 2 * H // 3, H)
    lw = xr1 - xr0 + 1
    # y ticks: runs leaving the y axis to the left
    cand = [r for r in range(0, xr1 + 1) if lw <= _run_len(ink[r, :yc0][::-1]) <= 8 * lw]
    yt = [(a + b) / 2 for a, b in _groups(cand, gap=2) if b - a <= 3 * lw]
    # x ticks: runs leaving the x axis downwards
    cand = [c for c in range(yc0, W) if lw <= _run_len(ink[xr1 + 1:, c]) <= 8 * lw]
    xt = [(a + b) / 2 for a, b in _groups(cand, gap=2) if b - a <= 3 * lw]
    if len(yt) > len(ylabels):
        yt = D.regular_ticks(yt)
    if len(xt) > len(xlabels):
        xt = D.regular_ticks(xt)
    if len(yt) != len(ylabels) or len(xt) != len(xlabels):
        raise ValueError(f"ticks found x {xt} y {yt}")
    yt = sorted(yt, reverse=True)
    xt = sorted(xt)
    yv = [float(s) for s in ylabels]
    xv = [float(s) for s in xlabels]
    ky, by = np.polyfit(yt, yv, 1)
    kx, bx = np.polyfit(xt, xv, 1)
    ymis = float(np.max(np.abs(np.polyval([ky, by], yt) - yv)) / abs(ky))
    xmis = float(np.max(np.abs(np.polyval([kx, bx], xt) - xv)) / abs(kx))
    return {"ink": ink, "lw": lw, "y": (ky, by), "x": (kx, bx), "ymis": ymis, "xmis": xmis,
            "yband": (yc0, yc1), "xband": (xr0, xr1), "top": int(min(yt))}


def read(image, at, which):
    cal = calibrate(image)
    ink, lw = cal["ink"], cal["lw"]
    ky, by = cal["y"]
    kx, bx = cal["x"]
    xr0, _ = cal["xband"]
    top = max(cal["top"] - 3 * lw, 0)
    # keep only long connected lines (curves, axes): letters of the legend and labels drop out
    lab, n = ndi.label(ink, structure=np.ones((3, 3)))
    keep = np.zeros(n + 1, bool)
    for i, sl in enumerate(ndi.find_objects(lab), start=1):
        if max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) >= 30 * lw:
            keep[i] = True
    ink = keep[lab]
    out = []

    def val(r):
        return float(ky * r + by)

    for s in at:
        x = float(s)
        c = int(round((x - bx) / kx))
        if c <= cal["yband"][1] + lw or c >= ink.shape[1]:
            out.append({"x": x, "y": None, "note": "outside the plot"})
            continue
        col = ink[top:xr0, c]
        runs = [(a + top, b + top) for a, b in _groups(np.where(col)[0].tolist(), gap=1)
                if b - a + 1 >= max(2, lw // 2)]
        touching = [R for R in runs if R[1] >= xr0 - 2]
        clear = [R for R in runs if R[1] < xr0 - 2]
        r = half = None
        note = ""
        # one clear run high up (above 0.8) carries both curves; lower down it is curve b alone
        # and curve a lies inside the x axis line
        merged = len(clear) == 1 and not touching and val((clear[0][0] + clear[0][1]) / 2) > 0.8
        if which == "b":
            if clear:
                R = clear[0]
                if merged and R[1] - R[0] + 1 > 1.5 * lw:
                    r, half = R[0] + lw / 2, lw / 2
                    note = "curves merged: top edge plus half a line"
                else:
                    r, half = (R[0] + R[1]) / 2, (R[1] - R[0] + 1) / 2
                    note = "topmost run"
        else:
            if len(clear) >= 2:
                R = clear[-1]
                r, half = (R[0] + R[1]) / 2, (R[1] - R[0] + 1) / 2
                note = "lowest run"
            elif merged:
                R = clear[0]
                if R[1] - R[0] + 1 > 1.5 * lw:
                    r, half = R[1] - lw / 2, lw / 2
                    note = "curves merged: bottom edge less half a line"
                else:
                    r, half = (R[0] + R[1]) / 2, (R[1] - R[0] + 1) / 2
                    note = "curves merged into one line"
            else:
                r, half = xr0 - lw / 2, lw / 2
                note = "on the x axis"
        if r is None:
            out.append({"x": x, "y": None, "note": "no run found"})
            continue
        h = half + 0.5 + cal["ymis"]
        y, ylo, yhi = val(r), val(r + h), val(r - h)
        out.append({"x": x, "y": y, "lo": min(ylo, yhi), "hi": max(ylo, yhi), "px": [c, r],
                    "px_lo": r - h, "px_hi": r + h, "note": note})
    return out
