"""Fig. 4 of Goldwyn & Shea-Brown 2011 (the modified Na+/K+ model, step of current at 50 ms): calibration of
each panel and reading of its curves. Helpers in _g.py and _fig1.py.

Calibration, from the crop itself:
- the y axis is the leftmost long black vertical line; its lower end is the x axis (the curves along the
  x axis hide that line in B, C and D);
- x: the y axis is the first labelled time (40 ms, or 50 ms in E), and the inward (upward) tick marks
  standing on the x axis, left to right, are the next labels (50, 60, 70 ms; or 51 ... 55 ms in E);
  fitted with a line, misfit reported;
- y: the inward (rightward) tick marks on the y axis, top to bottom, matched to the labels printed beside
  them, plus the x axis as 0 where the 0 label sits at the axis (C, D, E). In A the 0 mV label is
  above the x axis and its tick is under the trace, so A uses the 100 and 50 mV ticks only; in B the
  axis line is hidden under the blue curve, so B uses the 0.6 and 0.3 ticks only. C and D have
  unlabelled ticks between 0 and the top label; they are not used. B carries two sets of ticks (two
  overlaid axes, both ending at the x axis): the set beside the labels 0.6 and 0.3 is used, and each
  value's upper bound is widened to what the other set would give (see the reading's note).

Curves: _fig1.read_curve (centre of the stroke in the column; on steep segments where the stroke's
horizontal midpoint passes the column). Red ('Syst. Size') is drawn over black ('Markov'), so black is read
from its own visible pixels with red as the covering colour.

Histogram (E): at each requested bin the error bar of the model's colour is found as the pair of short
horizontal caps (25-110 px wide) nearest the bin's column; the point is the midpoint of the caps and the
caps are the bar's ends. Where the caps merge with the line (small counts) the stroke's centre and extent
are used instead.
"""
import importlib.util
from pathlib import Path

import numpy as np

_here = Path(__file__).with_name
_spec = importlib.util.spec_from_file_location("_g", _here("_g.py"))
_g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_g)
_spec = importlib.util.spec_from_file_location("_fig1", _here("_fig1.py"))
_f1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_f1)

# panel -> (x labels from the y axis rightwards, y labels of the ticks used (top to bottom), tick indices
#           used among the ticks found top to bottom, whether the x axis is y = 0)
PANELS = {
    "A": ([40, 50, 60, 70], [100.0, 50.0], [0, 1], False),
    "B": ([40, 50, 60, 70], [0.6, 0.3], [0, 2], False),  # the axis line is hidden under the blue curve
    "C": ([40, 50, 60, 70], [4e-5], [0], True),
    "D": ([40, 50, 60, 70], [3e-4], [0], True),
    "E": ([50, 51, 52, 53, 54, 55], [100.0, 50.0], [0, 1], True),
}


def calibration(image, panel):
    xlabels, ylabels, yidx, zero_at_axis = PANELS[panel]
    yc, right, ytop, ybot = _g.yaxis(image)
    m = _g.masks(image)
    b = m["black"]
    # thickness of the axis lines: the y axis's width (the x axis is drawn with the same line)
    cols = b[int((ytop + ybot) / 2), int(right) - 30: int(right) + 1]
    thick = int(cols.sum()) or 8
    axis_row = ybot - (thick - 1) / 2
    top_edge = ybot - thick + 1
    # x: the tick marks are partly hidden by curves along the axis, so the labels are used: each label
    # is centred on its tick. The first label is the y axis itself (its label runs into the y axis's
    # "0"); the others are the clusters of black glyphs in the band just below the axis, right of the
    # first label, separated by gaps of more than 40 px.
    band = b[int(ybot) + 10: int(ybot) + 120, int(right) + 90:]
    cols = np.where(band.any(axis=0))[0]
    groups, cur = [], []
    for c in cols:
        if cur and c - cur[-1] > 40:
            groups.append(cur)
            cur = []
        cur.append(int(c))
    if cur:
        groups.append(cur)
    xt = [int(right) + 90 + (g[0] + g[-1]) / 2 for g in groups if 50 <= g[-1] - g[0] <= 250]
    # each label's position is then refined to its tick where the tick shows: within 40 px of the label
    # centre, the columns whose black count in the 60 rows above the axis's bottom exceeds the window's
    # median by 8 or more, as one group at most 16 px wide
    refined = []
    for x in xt:
        lo = int(x) - 40
        cnt = b[int(ybot) - 60: int(ybot) + 1, lo: lo + 81].sum(axis=0).astype(float)
        exc = np.where(cnt - np.median(cnt) >= 8)[0]
        gs = _g._groups(exc)
        if len(gs) == 1 and len(gs[0]) <= 16:
            refined.append(lo + (gs[0][0] + gs[0][-1]) / 2)
        else:
            refined.append(x)
    xt = refined
    if len(xt) != len(xlabels) - 1:
        raise ValueError(f"panel {panel}: found {len(xt)} x ticks, expected {len(xlabels) - 1}")
    xa, xb, xmis = _g.fit([yc] + xt, xlabels)
    # y ticks: short black horizontal marks to the right of the y axis
    band = b[int(ytop): int(axis_row) - 25, int(right) + 3: int(right) + 25]
    rows = np.where(band.sum(axis=1) >= 18)[0]
    yt = [int(ytop) + (g[0] + g[-1]) / 2 for g in _g._groups(rows) if len(g) <= 16]
    used = [yt[i] for i in yidx]
    rr, vv = list(used), list(ylabels)
    if zero_at_axis:
        rr.append(axis_row)
        vv.append(0.0)
    ya, yb, ymis = _g.fit(rr, vv)
    alt = None
    if panel == "B":  # the second set of ticks, read as the same labels
        other = [yt[i] for i in (1, 3)]
        alt = _g.fit(other, [0.6, 0.3])
    return {"xa": xa, "xb": xb, "ya": ya, "yb": yb, "r_lo": ytop + 5, "r_hi": ybot + 12,
            # black curves are read only above the x ticks (which stand up to 25 px above the axis)
            "c_lo": right + 4, "mis": ymis + abs(yb) * 1.0, "cal_frac": 0.0, "axis_row": top_edge - 25,
            "xmis": xmis, "alt": alt, "right": right}


def read_curve(image, at, panel, color, thick, under=None, pick="largest"):
    cal = calibration(image, panel)
    out = _f1.read_curve(image, at, cal, color, thick, under=under, pick=pick)
    if cal["alt"] is not None:
        a2, b2, _ = cal["alt"]
        for p in out:
            if p.get("y") is None:
                continue
            y2 = a2 + b2 * p["px"][1]
            p["lo"], p["hi"] = min(p["lo"], y2), max(p["hi"], y2)
            p["note"] = (f"interval made to include {y2:.4g}, the value on the second, unlabelled set of "
                         "y ticks (two overlaid axes; the labelled set is used)")
    return out


def read_hist(image, at, color, under=None):
    cal = calibration(image, "E")
    m = _g.masks(image)
    own = m[color]
    joint = own | m[under] if under else own
    r_lo, r_hi = int(cal["r_lo"]), int(cal["axis_row"]) + 24  # down to the top of the x axis line
    out = []
    for x in at:
        c = int(round((x - cal["xa"]) / cal["xb"]))
        # caps: rows where the colour runs horizontally 25-110 px across a column near c
        caps = []
        for r in range(r_lo, r_hi):
            row = own[r, c - 60: c + 61]
            for g in _g._groups(np.where(row)[0]):
                w = g[-1] - g[0] + 1
                ctr = c - 60 + (g[0] + g[-1]) / 2
                if 25 <= w <= 110 and abs(ctr - c) <= 25:
                    caps.append((r, ctr, w))
        capg = []  # group consecutive rows into caps
        for r, ctr, w in caps:
            if capg and r - capg[-1][-1][0] <= 2:
                capg[-1].append((r, ctr, w))
            else:
                capg.append([(r, ctr, w)])
        capg = [(np.mean([q[0] for q in g]), np.mean([q[1] for q in g])) for g in capg if len(g) <= 14]
        pair = None
        for i in range(len(capg)):
            for j in range(i + 1, len(capg)):
                (ra, ca), (rb, cb) = capg[i], capg[j]
                if abs(ca - cb) > 8 or not (6 < rb - ra < 300):
                    continue
                cc = int(round((ca + cb) / 2))
                seg = joint[int(ra): int(rb) + 1, cc - 3: cc + 4].any(axis=1)
                if seg.mean() > 0.9 and (pair is None or rb - ra < pair[1] - pair[0]):
                    pair = (ra, rb, cc)
        if pair is not None:
            ra, rb, cc = pair
            row = (ra + rb) / 2
            y = cal["ya"] + cal["yb"] * row
            top = cal["ya"] + cal["yb"] * ra
            bot = cal["ya"] + cal["yb"] * rb
            d = abs(cal["yb"]) * 4 + cal["mis"]
            out.append({"x": x, "y": y, "lo": bot - d, "hi": top + d, "px": [cc, row],
                        "px_lo": ra, "px_hi": rb, "bar_lo": bot, "bar_hi": top,
                        "bar_lo_outer": bot - d, "bar_hi_outer": top + d,
                        "note": "midpoint of the error bar's caps"})
            continue
        rows = np.where(joint[r_lo:r_hi, c])[0] + r_lo
        groups = [g for g in _g._groups(rows) if own[g[0]:g[-1] + 1, c].sum() >= 2]
        if color == "black":  # an x tick (black, standing on the axis, at whole ms) is not a point
            groups = [g for g in groups if not (g[0] > r_hi - 30 and abs(x - round(x)) < 0.03)] or groups
        if not groups:
            out.append({"x": x, "y": None, "note": "no stroke of this colour visible at this bin"})
            continue
        g = max(groups, key=lambda q: q[-1])
        mine = np.where(own[g[0]:g[-1] + 1, c])[0] + g[0]
        r_t, r_b = int(mine.min()), int(mine.max())
        row = (r_t + r_b) / 2
        y = cal["ya"] + cal["yb"] * row
        lo = cal["ya"] + cal["yb"] * (g[-1] + 1) - cal["mis"]
        hi = cal["ya"] + cal["yb"] * (g[0] - 1) + cal["mis"]
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [c, row], "px_lo": g[0], "px_hi": g[-1],
                    "bar_lo": cal["ya"] + cal["yb"] * r_b, "bar_hi": cal["ya"] + cal["yb"] * r_t,
                    "bar_lo_outer": lo, "bar_hi_outer": hi,
                    "note": "caps not separable from the line: the stroke's extent bounds the error bar"})
    return out


READINGS = {
    "fig4a_v": ("curve", "A", "black", 14, None, "largest"),
    "fig4b_na": ("curve", "B", "blue", 16, None, "bottom"),
    "fig4b_k": ("curve", "B", "green", 16, None, "bottom"),
    "fig4c_markov": ("curve", "C", "black", 14, "red", "largest"),
    "fig4c_syst": ("curve", "C", "red", 14, None, "bottom"),
    "fig4d_markov": ("curve", "D", "black", 14, "red", "bottom"),
    "fig4d_syst": ("curve", "D", "red", 14, None, "bottom"),
    "fig4e_markov": ("hist", "E", "black", None, "red", None),
    "fig4e_syst": ("hist", "E", "red", None, None, None),
}


def read_named(image, at, name):
    kind, panel, color, thick, under, pick = READINGS[name]
    if kind == "hist":
        return read_hist(image, at, color, under=under)
    return read_curve(image, at, panel, color, thick, under=under, pick=pick)
