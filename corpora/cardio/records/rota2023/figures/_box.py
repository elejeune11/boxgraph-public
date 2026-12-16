"""Shared code for the box plots of Fig. 5(e), 5(f) (PDF p. 8; GraphPad style, log10 y axis):
one box per series and applied pressure difference, black (experimental) and grey (computational).
The caption does not say what the whiskers are (min-max or a percentile).

Calibration, from the image: the axis lines are the black lines (grey under 100) spanning most of
the crop (the y axis the leftmost column group, the x axis the lowest row group). y ticks point
left from the y axis (the top and bottom decades are the frame lines' own extensions); they are
matched in order to the printed decade labels and a straight line is fitted in log10. x ticks
point down from the x axis, one per category; each box belongs to the nearest tick, and the ticks
take the printed category labels in order (100, 200, 400 Pa).

Boxes: a series mask (black: grey under 90; grey: grey 100-195 with little colour, which leaves
out the light face of the filled boxes), inside the axes. Each connected component is one box with
its whiskers. The box's outline rows are the rows where the component is at least 70% of its full
width; the outline thickness t is the run of ink down from the box's top row at a column a quarter
of the way across. q3 and q1 are the centres of the top and bottom outline (t/2 inside the outer
rows); the median is the centre of the dark run(s) between them at that column (when it merges
with an edge, the merged run's far half). The whisker ends are the topmost and bottommost ink rows
of the component near its centre column, t/2 inward (the caps' centres). A whisker that reaches
the x axis is clipped there: its end is not shown, and the point is left out. Interval:
t/4 + 2 px + the calibration misfit, converted on the log axis.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

_spec = importlib.util.spec_from_file_location("rota_fig", Path(__file__).with_name("_rota.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

STATS = ("whisker_lo", "q1", "median", "q3", "whisker_hi")


def calibrate(image, y_labels, cat_labels):
    g = F.gray(image)
    ink = g < 100
    rows = F.lines(ink, 0, 0.5)
    cols = F.lines(ink, 1, 0.4)
    left, bot = cols[0], rows[-1]
    top = rows[0]
    yc = F.tick_candidates(ink, left, "y", -1, 15, 200, top[0] - 5, bot[1] + 5, maxw=60)
    y = F.fit_axis_desc(yc, y_labels, "log10", "y")
    xc = sorted(F.tick_candidates(ink, bot, "x", 1, 15, 200, left[1] + 10, ink.shape[1], maxw=60))
    if len(xc) != len(cat_labels):
        raise RuntimeError(f"x: {len(xc)} category ticks for {len(cat_labels)} labels: {xc}")
    right = cols[-1] if len(cols) > 1 else (ink.shape[1] - 1, ink.shape[1] - 1)
    box = ((left[0] + left[1]) / 2.0, (top[0] + top[1]) / 2.0, (right[0] + right[1]) / 2.0, (bot[0] + bot[1]) / 2.0)
    return dict(y=y, xt=xc, cats=cat_labels, box=box, g=g, ink=ink, axis_row=bot[0])


def mask(image, series):
    im = image[..., :3].astype(int)
    g = im.mean(axis=2)
    sat = im.max(axis=2) - im.min(axis=2)
    if series == "black":
        return g < 90
    return (g >= 100) & (g <= 195) & (sat < 40)


def boxes(image, cal, series):
    m = F.inside(mask(image, series), cal["box"], inset=12)
    out = []
    for b in F.blobs(m, 2000):
        rr, cc = b["rows"], b["cols"]
        c0, c1 = cc.min(), cc.max()
        W = c1 - c0 + 1
        width = np.bincount(rr - rr.min(), minlength=rr.max() - rr.min() + 1)
        # per-row horizontal extent
        ext = np.zeros(len(width))
        for r in np.unique(rr):
            sel = cc[rr == r]
            ext[r - rr.min()] = sel.max() - sel.min() + 1
        boxrows = np.flatnonzero(ext >= 0.7 * W) + rr.min()
        btop, bbot = int(boxrows.min()), int(boxrows.max())
        sub = np.zeros((rr.max() + 2, W + 2), bool)
        sub[rr, cc - c0] = True
        qc = int(round(0.25 * W))
        prof = sub[:, qc]
        runs = [(s, e) for s, e in F.runs(prof) if s >= btop - 2 and e <= bbot + 3]
        t = float(np.median([e - s for s, e in runs[:1] + runs[-1:]]))
        q3 = btop + t / 2.0
        q1 = bbot + 1 - t / 2.0
        mid = runs[1:-1]
        if mid:
            med = float(np.mean([(s + e - 1) / 2.0 for s, e in mid]))
            mnote = ""
        else:
            # the median merged with an outline: the thicker of the two edge runs holds it
            (s0, e0), (s1, e1) = runs[0], runs[-1]
            if (e0 - s0) >= (e1 - s1):
                med = s0 + t + ((e0 - s0) - t) / 2.0
            else:
                med = e1 - t - ((e1 - s1) - t) / 2.0
            mnote = "; the median line merges with a box edge"
        ccol = int(round((c0 + c1) / 2.0)) - c0
        cen = sub[:, max(ccol - 3, 0):ccol + 4].any(axis=1)
        ink_rows = np.flatnonzero(cen)
        whi = ink_rows.min() + t / 2.0
        wlo = ink_rows.max() + 1 - t / 2.0
        clipped = ink_rows.max() >= cal["box"][3] - 12 - 3
        out.append(dict(col=(c0 + c1) / 2.0, t=t, vals=dict(whisker_lo=wlo, q1=q1, median=med, q3=q3, whisker_hi=whi),
                        clipped=clipped, mnote=mnote))
    return out


def read_stat(image, y_labels, cat_labels, series, stat):
    cal = calibrate(image, y_labels, cat_labels)
    y = cal["y"]
    res = []
    for bx in boxes(image, cal, series):
        k = int(np.argmin([abs(bx["col"] - t) for t in cal["xt"]]))
        r = bx["vals"][stat]
        err = bx["t"] / 4.0 + 2.0 + y.mis
        d = {"x": float(cat_labels[k]), "y": y.value(r), "lo": y.value(r + err), "hi": y.value(r - err),
             "px": [bx["col"], r], "px_lo": r - err, "px_hi": r + err,
             "note": f"{series} box at column {bx['col']:.0f}: {stat} at row {r:.1f} (outline {bx['t']:.0f} px)"}
        if stat == "median":
            d["note"] += bx["mnote"]
        if stat == "whisker_lo" and bx["clipped"]:
            continue  # the whisker reaches the x axis, clipped there: its end is not shown
        res.append(d)
    return sorted(res, key=lambda d: d["x"])
