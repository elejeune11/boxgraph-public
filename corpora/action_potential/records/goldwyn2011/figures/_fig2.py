"""Fig. 2 of Goldwyn & Shea-Brown 2011 (ISI mean, A, and CV, B, against I_DC): calibration and reading of one
model's points. Helpers in _g.py.

Calibration from the crop: each panel's x axis is its longest black horizontal line, its y axis the
leftmost long black vertical line in the panel. x: the y axis is I_DC = 0 and the small inward ticks on the
x axis are the labelled 4, 8 and 12 uA/cm2 (fitted with the axis). y: the axis is 0, and the visible inward
tick on the y axis is the labelled 50 ms (A; the 100 tick is hidden under the curves at I = 0), or the ticks
are the labelled 0.5 and 1 (B).

Points: each model is a polyline of one colour through its points at the integer currents, with small error
bars (SEM of ten repeats, four for the Markov chain) that hardly show beyond the stroke. At each current the
point is the centre of the model's stroke in that column; the stroke's extent bounds the error bar. The
models are drawn in the legend's order (Markov chain, Subunit, V. Clamp, Syst. Size, Current), so a model's
stroke may be covered by the later ones: its own visible pixels then give the value, and the whole covered
cluster the interval. A model with no visible pixels at a current gives no value there.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_g", Path(__file__).with_name("_g.py"))
_g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_g)

ORDER = ["black", "blue", "green", "red", "cyan"]
PANELS = {"A": (300, 0, 1950, 1700), "B": (2300, 0, 4000, 1700)}  # regions of the two panels in the crop


def calibration(image, panel):
    b = _g.masks(image)["black"]
    c0, r0, c1, r1 = PANELS[panel]
    sub = b[r0:r1, c0:c1]
    rs = sub.sum(axis=1)
    xr = _g._groups(np.where(rs > 0.6 * rs.max())[0])[-1]
    top, axis_row = r0 + xr[0], r0 + (xr[0] + xr[-1]) / 2
    yc, right, ytop, _ = _g.yaxis(image, PANELS[panel])
    band = b[top - 12: top - 1, c0:c1]
    xt = [(g[0] + g[-1]) / 2 + c0 for g in _g._groups(np.where(band.sum(axis=0) >= 8)[0]) if len(g) <= 16]
    xt = [x for x in xt if x > right + 20][:3]
    xa, xb, xmis = _g.fit([yc] + xt, [0, 4, 8, 12])
    band = b[r0:top, right + 2: right + 12]
    yt = [(g[0] + g[-1]) / 2 + r0 for g in _g._groups(np.where(band.sum(axis=1) >= 8)[0]) if len(g) <= 16]
    if panel == "A":
        t50 = min(yt, key=lambda r: abs(r - (axis_row - 0.5 * (axis_row - ytop))))
        ya, yb, ymis = _g.fit([axis_row, t50], [0.0, 50.0])
        yt = [t50]
    else:
        t1 = min(yt)
        t05 = min(yt, key=lambda r: abs(r - (axis_row + t1) / 2))
        ya, yb, ymis = _g.fit([axis_row, t05, t1], [0.0, 0.5, 1.0])
        yt = [t05, t1]
    # a legend frame: another long horizontal black line above the axis; nothing is read above its lower
    # edge in the columns it spans
    legend = None
    lines = _g._groups(np.where(rs > 0.6 * rs.max())[0])[:-1]
    if lines:
        lb = lines[-1]
        run = max(_g._groups(np.where(sub[lb[0]:lb[-1] + 1].all(axis=0))[0]), key=len)  # the frame's edge
        legend = (c0 + run[0] - 10, r0 + lb[-1] + 4)
    axis_top = r0 + int(np.where(b[r0:top, int(yc)])[0].min())  # curves crossing the axis may break it
    return {"xa": xa, "xb": xb, "ya": ya, "yb": yb, "r_lo": axis_top + 3, "r_hi": top - 14, "mis": ymis,
            "right": right, "yticks": yt, "legend": legend}


def _frame(black, g, c, span=150):
    """True when a black cluster is part of a long horizontal line (the legend's frame), not a curve."""
    r = (g[0] + g[-1]) // 2
    row = black[r]
    lo = c
    while lo > 0 and row[lo - 1]:
        lo -= 1
    hi = c
    while hi < len(row) - 1 and row[hi + 1]:
        hi += 1
    return hi - lo > span


def read_points(image, at, panel, color):
    cal = calibration(image, panel)
    m = _g.masks(image)
    own = m[color]
    joint = own.copy()
    for later in ORDER[ORDER.index(color) + 1:]:
        joint |= m[later]
    out = []
    for x in at:
        c = int(round((x - cal["xa"]) / cal["xb"]))
        edge = c <= cal["right"] + 3
        if edge:  # I_DC = 0 lies on the y axis line: read just right of it, within the error bar's cap
            c = int(cal["right"]) + 4
        r_lo = int(cal["r_lo"])
        if cal["legend"] and c >= cal["legend"][0]:
            r_lo = max(r_lo, cal["legend"][1])
        rows = np.where(joint[r_lo: int(cal["r_hi"]), c])[0] + r_lo
        if edge:  # the y axis's own ticks stand into the plot there
            rows = np.array([r for r in rows if all(abs(r - t) > 10 for t in cal["yticks"])], dtype=int)
        groups = [g for g in _g._groups(rows) if own[g[0]:g[-1] + 1, c].sum() >= 2
                  and not (color == "black" and _frame(m["black"], g, c))]
        if not groups:
            out.append({"x": x, "y": None, "note": "no point of this colour visible at this current"})
            continue
        g = max(groups, key=lambda q: q[-1])  # the lowest: legend lines of the same colour lie above the curves
        mine = np.where(own[g[0]:g[-1] + 1, c])[0] + g[0]
        r_top, r_bot = int(mine.min()), int(mine.max())
        covered = (r_top > g[0]) or (r_bot < g[-1])
        row = (r_top + r_bot) / 2
        y = cal["ya"] + cal["yb"] * row
        lo_row, hi_row = (g[-1], g[0]) if covered else (r_bot, r_top)
        if edge:  # a few columns off the point, on a steep line: widen by 25 rows each way
            lo_row, hi_row = lo_row + 25, hi_row - 25
        y_lo = cal["ya"] + cal["yb"] * (lo_row + 1) - cal["mis"]
        y_hi = cal["ya"] + cal["yb"] * (hi_row - 1) + cal["mis"]
        y_lo, y_hi = min(y_lo, y_hi), max(y_lo, y_hi)
        out.append({"x": x, "y": y, "lo": y_lo, "hi": y_hi, "px": [c, row], "px_lo": hi_row, "px_hi": lo_row,
                    "bar_lo": cal["ya"] + cal["yb"] * r_bot, "bar_hi": cal["ya"] + cal["yb"] * r_top,
                    "bar_lo_outer": y_lo, "bar_hi_outer": y_hi,
                    "note": ("partly covered by later curves; " if covered else "")
                    + "error bar within the stroke's extent"
                    + ("; read just right of the y axis, which covers I_DC = 0" if edge else "")})
    return out


def read_named(image, at, name):
    _, panel, model = name.split("_")
    color = {"mc": "black", "subunit": "blue", "vclamp": "green", "syst": "red", "current": "cyan"}[model]
    return read_points(image, at, panel, color)
