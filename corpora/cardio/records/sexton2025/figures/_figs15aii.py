"""Fig. S15A(ii) (p. 65): violin plots of cell area (um^2) for live (green, index 1) and dead (red,
index 2) cells. Inside each violin a dashed line marks the median and two dotted lines the quartiles (the
plotting program's convention for violins; the caption does not say). Each reading is one statistic, named
by its wrapper file: figs15aii_<median|q1|q3>.py.

Calibration: the y axis is the thickest vertical dark line in the left half (dark < 100); its ticks are
the dark runs of at least 15 of the 25 px left of it, matched from the bottom to 0, 500, 1000, 1500. The
x axis is the long dark row at the bottom; its two ticks below it are the violins' columns (1 Live, 2 Dead).

Lines: in each violin's column, the fill (a saturated colour: channel spread over 80) gives the interior,
row by row; a row whose interior (5 px in from the fill's edges) is over 20 % black ink (every channel
below 80) is part of a line. Only the fill joined to the x axis (the violin, not the legend swatches) is
searched.
Rows group into lines (gaps over 3 px split them). A line's ink pieces tell dashes from dots: the median
line's pieces are longer than 15 px, the quartile lines' shorter. The value is the line's centre row;
the interval adds its half-thickness, 0.5 px and the axis misfit.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402


def _calibrate(image):
    g = C.gray(image)
    dark = g < 100
    H, W = dark.shape
    cs = dark[:, : W // 2].sum(axis=0)
    best = int(np.argmax(cs))
    cols = [c for c in range(W // 2) if cs[c] >= 0.9 * cs[best]]
    c_lo, c_hi = min(cols), max(cols)
    rs = dark[:, c_hi:].sum(axis=1)
    xrow = int(np.argmax(rs))
    rows = [r for r in range(H) if rs[r] >= 0.9 * rs[xrow]]
    r_lo, r_hi = min(rows), max(rows)
    yt = [t[0] for t in C.ticks_on_vertical(image, c_lo, c_hi, "out", 25, 0, r_hi + 5, 100, 15)]
    if len(yt) != 4:
        raise RuntimeError(f"expected 4 y ticks, found {yt}")
    ax_y = C.Axis(sorted(yt, reverse=True), [0, 500, 1000, 1500])
    xt = [t[0] for t in C.ticks_on_horizontal(image, r_lo, r_hi, "out", 25, c_hi + 20, W, 100, 15)]
    if len(xt) != 2:
        raise RuntimeError(f"expected 2 x ticks, found {xt}")
    return ax_y, xt, r_lo


def _lines(image, xc, r_bottom):
    img = image[..., :3].astype(int)
    dark = img.max(axis=2) < 80  # black ink; the green fill (about 15, 145, 70) is dark by mean grey
    fill = np.ptp(img, axis=2) > 80
    a, b = int(xc - 150), int(xc + 150)
    hits = []
    pieces = {}
    # the violin: the run of rows with fill in this window that reaches down to near the x axis
    has = fill[:r_bottom, a:b].sum(axis=1) >= 3
    runs_ = [(s, e) for s, e in C.runs(has) if e >= r_bottom - 60]
    if not runs_:
        return []
    v0, v1 = runs_[-1]
    for r in range(v0, v1):
        f = np.flatnonzero(fill[r, a:b])
        if len(f) < 15:
            continue
        lo, hi = a + f[0] + 5, a + f[-1] - 5
        if hi - lo < 10:
            continue
        seg = dark[r, lo:hi]
        if seg.mean() > 0.2:
            hits.append(r)
            pieces[r] = [e - s for s, e in C.runs(seg)]
    out = []
    for m in C.merge(hits, gap=3):
        rows = range(m[1], m[2] + 1)
        lens = [p for r in rows for p in pieces.get(r, [])]
        out.append({"centre": m[0], "half": (m[2] - m[1] + 1) / 2.0, "dashed": bool(np.median(lens) > 15)})
    return out


def read_named(image, at, filename):
    stat = os.path.splitext(os.path.basename(filename))[0].split("_")[1]
    ax_y, xt, r_bottom = _calibrate(image)
    out = []
    for xv in at:
        k = int(float(xv))
        lines = sorted(_lines(image, xt[k - 1], r_bottom), key=lambda d: d["centre"])  # top first
        kinds = "".join("D" if d["dashed"] else "d" for d in lines)
        if kinds != "dDd":
            out.append({"x": float(xv), "y": None, "note": f"expected dotted, dashed, dotted lines from the top, found {kinds!r}"})
            continue
        d = {"q3": lines[0], "median": lines[1], "q1": lines[2]}[stat]
        h = d["half"] + 0.5 + ax_y.misfit
        lo, hi = sorted((ax_y.val(d["centre"] + h), ax_y.val(d["centre"] - h)))
        out.append({"x": float(xv), "y": float(ax_y.val(d["centre"])), "lo": float(lo), "hi": float(hi),
                    "px": [float(xt[k - 1]), float(d["centre"])], "px_lo": d["centre"] + h, "px_hi": d["centre"] - h,
                    "note": f"line {2 * d['half']:.0f} px thick; y misfit {ax_y.misfit:.2f} px"})
    return out
