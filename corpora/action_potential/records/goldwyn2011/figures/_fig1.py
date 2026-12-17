"""Fig. 1 (B, C, D) of Goldwyn & Shea-Brown 2011: calibration of each panel and of the two insets, and
reading of one coloured curve. Helpers in _g.py.

Main panels: the y axis is the leftmost long black vertical line, and its lower end is the x axis (the
curves along the x axis hide that line). x: the axis at 30 ms, and the inward ticks nearest 60 and 90 ms
(the rightmost tick is 90; 60 is the tick nearest the middle). y: the labelled top tick (0.4 in B, 3E-5 in
C, 3E-4 in D) against the axis's lower end (0); in B the 0.2 tick is used as well.
Insets: the box is the rectangle of long black lines; its left and right edges are the labelled 40 and
60 ms, its bottom and top edges the labelled 0 and 5E-8 (C) or 1E-5 (D). The labels sit at the box edges
but are not on ticks, so the y calibration carries an extra 3% uncertainty.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_g", Path(__file__).with_name("_g.py"))
_g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_g)


def main_calibration(image, top_value, second=None):
    yc, right, ytop, ybot = _g.yaxis(image)
    # x: the curves along the axis hide the ticks, so the labels 30, 60 and 90 are found as the three
    # clusters of black glyphs just below the axis, each centred on its tick
    b = _g.masks(image)["black"]
    band = b[int(ybot) + 20: int(ybot) + 115, :]
    cols = np.where(band.any(axis=0))[0]
    groups, cur = [], []
    for c in cols:
        if cur and c - cur[-1] > 40:
            groups.append(cur)
            cur = []
        cur.append(int(c))
    if cur:
        groups.append(cur)
    labels = [(g[0] + g[-1]) / 2 for g in groups if 60 <= g[-1] - g[0] <= 250][:3]
    # the "30" label can run into the y axis's "0" label, so 30 ms is the y axis itself
    xa, xb, xmis = _g.fit([yc, labels[-2], labels[-1]], [30, 60, 90])
    yt = _g.yticks(image, right, ytop, ybot - 40, length=(14, 60))
    rows, vals = [yt[0], ybot], [top_value, 0.0]
    if second is not None:
        rows.insert(1, yt[1])
        vals.insert(1, second)
    ya, yb, ymis = _g.fit(rows, vals)
    return {"xa": xa, "xb": xb, "ya": ya, "yb": yb, "r_lo": ytop + 5, "r_hi": ybot + 12,
            "c_lo": right + 4, "mis": max(ymis, 0.0), "cal_frac": 0.0, "axis_row": ybot}


def inset_calibration(image, region, top_value):
    b = _g.masks(image)["black"]
    c0, r0, c1, r1 = region
    sub = b[r0:r1, c0:c1]
    cols = np.where(sub.sum(axis=0) > 0.6 * sub.shape[0] * 0.7)[0]
    rows = np.where(sub.sum(axis=1) > 0.6 * sub.shape[1] * 0.7)[0]
    cg = _g._groups(cols)
    rg = _g._groups(rows)
    left, right = cg[0], cg[-1]
    top = rg[0]
    cl, cr = c0 + (left[0] + left[-1]) / 2, c0 + (right[0] + right[-1]) / 2
    rt = r0 + (top[0] + top[-1]) / 2
    # the bottom edge may be hidden under a curve drawn along it: follow each side edge down from the top
    # edge through black or curve-coloured pixels (curves cross the edges), take the shorter of the two,
    # less half the thickness of the top edge
    m = _g.masks(image)
    ink = (m["black"] | m["blue"] | m["red"] | m["green"])[r0:r1, c0:c1]
    ends = []
    for g in (left, right):
        col = ink[:, g[len(g) // 2]]
        r = top[0]
        while r + 1 < len(col) and (col[r + 1] or col[min(r + 2, len(col) - 1)] or col[min(r + 3, len(col) - 1)]):
            r += 1
        ends.append(r)
    rb = r0 + min(ends) - (len(top) - 1) / 2
    if len(rg) >= 2 and rg[-1][0] - top[-1] > 200:  # the bottom edge is visible: use it
        rb = r0 + (rg[-1][0] + rg[-1][-1]) / 2
    xa, xb, _ = _g.fit([cl, cr], [40, 60])
    ya, yb, _ = _g.fit([rt, rb], [top_value, 0.0])
    return {"xa": xa, "xb": xb, "ya": ya, "yb": yb, "r_lo": r0 + top[-1] + 3, "r_hi": rb + 15,
            "c_lo": c0 + left[-1] + 3, "mis": 0.0, "cal_frac": 0.03}


INSET_C = (650, 180, 1900, 1020)   # search region for the left inset box of panel C, in its crop
INSET_D = (680, 180, 1900, 1000)   # and of panel D

# reading name -> (calibration, colour, stroke thickness in px, colour drawn over it, which stroke:
# "bottom" keeps clear of the legend line of the same colour; "track" takes, time by time in order, the
# stroke nearest the one read before, so that legend frames and axis ticks, also black, are passed over)
READINGS = {
    "fig1b_na": (("main", 0.4, 0.2), "blue", 14, None, "bottom"),
    "fig1b_k": (("main", 0.4, 0.2), "green", 14, None, "bottom"),
    "fig1c_main_exact": (("main", 3e-5, None), "black", 12, None, "track"),
    "fig1c_inset_exact": (("inset", INSET_C, 5e-8), "black", 12, None, "largest"),
    "fig1c_inset_subunit": (("inset", INSET_C, 5e-8), "blue", 16, None, "largest"),
    "fig1c_inset_syst": (("inset", INSET_C, 5e-8), "red", 20, "black", "largest"),
    "fig1d_inset_exact": (("inset", INSET_D, 1e-5), "black", 12, None, "largest"),
    "fig1d_inset_subunit": (("inset", INSET_D, 1e-5), "blue", 16, None, "largest"),
    "fig1d_inset_syst": (("inset", INSET_D, 1e-5), "red", 20, "black", "largest"),
    "fig1d_main_exact": (("main", 3e-4, None), "black", 12, None, "track"),
    "fig1d_main_subunit": (("main", 3e-4, None), "blue", 22, None, "top"),
}


def read_named(image, at, name):
    cal_spec, color, thick, under, pick = READINGS[name]
    if cal_spec[0] == "main":
        cal = main_calibration(image, cal_spec[1], cal_spec[2])
    else:
        cal = inset_calibration(image, cal_spec[1], cal_spec[2])
    return read_curve(image, at, cal, color, thick, under=under, pick=pick)


def _clusters(mask, col, r_lo, r_hi, gap):
    rows = np.where(mask[int(r_lo): int(r_hi), int(col)])[0] + int(r_lo)
    out, cur = [], []
    for r in rows:
        if cur and r - cur[-1] > gap:
            out.append(cur)
            cur = []
        cur.append(int(r))
    if cur:
        out.append(cur)
    return out


def read_curve(image, at, cal, color, thick, under=None, pick="largest", note=""):
    """Read the curve of `color` at each time in `at`. `under`: the colour drawn over it (its stroke is
    then the extent of its own pixels around the covering stroke). Steep segments are read where the
    stroke's horizontal midpoint passes the column."""
    m = _g.masks(image)
    mask = m[color]
    joint = mask | m[under] if under else mask
    r_hi = cal["r_hi"]
    if color == "black" and "axis_row" in cal:  # the x axis line is black too: stop just above it
        r_hi = cal["axis_row"] - 5
    out = []
    prev = None
    for t in at:
        c = int(round((t - cal["xa"]) / cal["xb"]))
        cl = [g for g in _clusters(joint, c, cal["r_lo"], r_hi, 2)
              if mask[g[0]:g[-1] + 1, c].any()]
        if under:  # the covered stroke must show on both sides of the covering one, or at least on one
            cl = [g for g in cl if mask[g[0]:g[-1] + 1, c].sum() >= 3]
        if not cl:
            out.append({"x": t, "y": None, "note": f"no {color} stroke visible here (hidden under another curve)"})
            continue
        if pick == "track" and prev is not None:
            g = min(cl, key=lambda q: abs((q[0] + q[-1]) / 2 - prev))
        elif pick in ("largest", "track"):
            g = max(cl, key=len)
        else:
            g = min(cl, key=lambda q: q[0]) if pick == "top" else max(cl, key=lambda q: q[-1])
        if len(g) > 2.5 * thick:
            tv = _g.trace_value(joint, c, g[0], g[-1] + 1, thick)
            row, half = tv
        else:
            if under:  # the extent of the covered colour's own pixels
                own = np.where(mask[g[0]:g[-1] + 1, c])[0] + g[0]
                lo_r, hi_r = int(own.min()), int(own.max())
            else:
                lo_r, hi_r = g[0], g[-1]
            row, half = (lo_r + hi_r) / 2, (hi_r - lo_r + 1) / 2
        prev = row
        y = cal["ya"] + cal["yb"] * row
        dy = abs(cal["yb"]) * (half + 1.0) + cal["mis"] + cal["cal_frac"] * abs(y)
        out.append({"x": t, "y": y, "lo": y - dy, "hi": y + dy, "px": [c, row],
                    "px_lo": row - half, "px_hi": row + half, "note": note or None})
    return out
