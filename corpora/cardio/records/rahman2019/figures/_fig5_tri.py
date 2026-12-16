"""Reading code for the functional MVD series (orange triangles) of Fig. 5 (PDF p. 8) in the panels
where most triangles are partly covered by the blue squares and red circles drawn over them (heart
rate, RPP). The axis calibration is the one in _fig5.py.

The plot is an embedded bitmap upscaled about six times, so edges come in blocks of about 6 px.
A triangle points up; its flat base is the one part that tells it apart from an error-bar cap or a
line. At each category column cx:
- base and cap candidates are rows where orange, within 12% of the category spacing of cx, reaches
  at least `HB` px to each side of it (a line crossing the column is one-sided), and orange, or
  blue/red drawn over it (another series' stem), fills at least 70% of cx +/- HB;
- a run of such rows with orange directly below it at cx (a stem) is not a base; nor is one with
  blue/red under more than half of its span (another series' marker drawn over the triangle may
  cover its true base); nor one that does not narrow upward by at least 5 px a side (a flat run is
  an error-bar cap). The base is the lowest run left. No base: the triangle is hidden;
- runs above the base are error-bar caps candidates;
- the triangle's height H is taken as its base width (a clean triangle in the MR panel of the same
  figure is as tall as wide), measured as the smallest symmetric base span among the accepted bases
  (lines crossing a base can only widen it). The marker centre is the middle of its bounding box,
  H/2 above the base; the centroid would be H/6 lower, which is added to the interval.
- the error bar: the lowest thin (under 0.4 H), near symmetric (CAP_ASYM) cap run no wider than a
  marker (CAP_MAX) above the apex (base - H) joined to it by a
  stem at cx that is orange or under another series' blue/red drawn over it; only the upper end is
  drawn, the lower end is its mirror. Without one the bar is at most the
  marker's half height.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("rahman_fig5", Path(__file__).with_name("_fig5.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)

HB = 17  # px each side of cx that a base or cap row must span (a third of a marker width at 1200 dpi)
BELOW = 6  # rows under a base that must be clear
CAP_ASYM = 14  # px: largest left/right difference of a cap row (its end may be under another cap)
CAP_MAX = 44  # px: a cap reaches no further than a marker's half width (about 35) and a block


def _span(orange_row, other_row, cx, w):
    """(left, right) reach of orange within cx +/- w, when the row is filled across cx +/- HB by
    orange or by blue/red drawn over it (at least 70%: a stem may cross); or None."""
    c = int(round(cx))
    cols = np.flatnonzero(orange_row[c - w:c + w + 1]) - w
    if len(cols) == 0 or cols[0] > -HB or cols[-1] < HB:
        return None
    if (orange_row | other_row)[c - HB:c + HB + 1].mean() < 0.7:
        return None
    return int(-cols[0]), int(cols[-1])


def read_series(image, y_labels, at):
    cal = F.calibrate(image, y_labels)
    r, g, b = (cal["rgb"][..., i] for i in range(3))
    orange = F.COLORS["orange"](r, g, b)
    other = F.COLORS["blue"](r, g, b) | F.COLORS["red"](r, g, b)
    top, bottom = max(cal["top"] - int(0.05 * cal["H"]), 0), cal["xa0"]
    cats = []
    w = int(0.12 * float(np.median(np.diff(cal["xt"]))))  # wider than a marker, short of the next
    for cx in cal["xt"]:
        c = int(round(cx))
        sym = np.zeros(cal["H"], bool)
        spans = {}
        for rr in range(top, bottom):
            s = _span(orange[rr], other[rr], cx, w)
            if s is not None and min(s) >= HB:
                sym[rr] = True
                spans[rr] = s
        runs = [(s, e) for s, e in F._runs(sym)]
        base = None
        for s, e in runs:
            under = orange[e:e + BELOW, c - 2:c + 3].any(axis=1)
            # covered: another series' colour under most of the base span (a thin stem is not)
            cover = other[e:e + BELOW, c - HB:c + HB + 1].any(axis=0).mean() > 0.5
            # a triangle narrows upward; a cap is flat
            narrows = min(spans[e - 1]) >= min(spans[s]) + 5
            if not under.any() and not cover and narrows:
                base = (s, e)  # runs are in row order: the last accepted is the lowest
        caps = [(s, e) for s, e in runs if base is None or e < base[0]]
        cats.append((cx, base, caps, spans))
    widths = [min(spans[base[1] - 1]) * 2 + 1 for cx, base, caps, spans in cats if base is not None]
    if not widths:
        raise RuntimeError("no triangle base found")
    H = float(min(widths))
    want = {int(round(float(a))) for a in (at or [])}
    res = []
    for i, (cx, base, caps, spans) in enumerate(cats):
        x = float(i + 1)
        if want and int(x) not in want:
            continue
        if base is None:
            res.append({"x": x, "y": None, "note": "no orange triangle base visible at this category: the triangle is covered by another series' marker"})
            continue
        brow = base[1] - 1
        mid = brow - H / 2.0
        err = 2.0 + 3.0 + H / 6.0 + cal["mis"]
        y = cal["ay"] + cal["by"] * mid
        dy = abs(cal["by"]) * err
        row = {"x": x, "y": float(y), "lo": float(y - dy), "hi": float(y + dy), "px": [float(cx), float(mid)],
               "px_lo": mid + err, "px_hi": mid - err}
        note = f"orange triangle base at row {brow} (marker height taken as {H:.0f} px), column {cx:.0f}"
        apex = brow - H
        c = int(round(cx))
        # a cap is thin, about as wide on both sides and no wider than a marker; a line crossing a
        # marker reaches further on one side
        above = [(s, e) for s, e in caps if e <= apex + 3 and (e - s) <= 0.4 * H
                 and all(abs(spans[rr][0] - spans[rr][1]) <= CAP_ASYM and max(spans[rr]) <= CAP_MAX
                         for rr in range(s, e))]
        cap = max(above, key=lambda se: se[1]) if above else None
        # the stem from the cap down to the apex: orange, or under another series drawn over it
        stem_ok = cap is not None and np.all((orange | other)[cap[1]:int(apex), c - 2:c + 3].any(axis=1))
        if stem_ok:
            cmid = (cap[0] + cap[1] - 1) / 2.0
            bar_hi = cal["ay"] + cal["by"] * cmid
            bar_lo = 2 * y - bar_hi
            be = abs(cal["by"]) * (2.0 + cal["mis"] + (cap[1] - cap[0]) / 2.0) + dy
            row.update(bar_lo=float(bar_lo), bar_hi=float(bar_hi), bar_lo_outer=float(bar_lo - be),
                       bar_hi_outer=float(bar_hi + be))
            note += f"; error bar cap at row {cmid:.0f} (upper end only drawn; lower end mirrored)"
        else:
            hh = abs(cal["by"]) * H / 2.0
            row.update(bar_lo=float(y - hh), bar_hi=float(y + hh), bar_lo_outer=float(y - hh - dy),
                       bar_hi_outer=float(y + hh + dy))
            note += "; no error bar cap seen above the triangle: at most the marker's half height"
        row["note"] = note
        res.append(row)
    return res
