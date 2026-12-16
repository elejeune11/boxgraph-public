"""Additions to _box.py for the box-plot panels of Figs. 1C, 3, 5, 6 and 7 (second figure pass).

_box.py is left as the first pass wrote it; this module reuses its calibration and its reading
of a single box, and changes only how the boxes are found:

- `min_width`: groups of ink columns narrower than this are dropped (a stray dot of the scan in
  Fig. 3C is about 14 px wide at 1200 dpi; boxes are 170-200 px wide);
- `skip_bottom_axis`: Figs. 5 and 7 draw a horizontal x axis at the lowest tick, which joins all
  the boxes into one group of columns; the rows from a little above the lowest tick down are then
  left out when finding the columns of the boxes (a box reaching to zero would lose only its
  lowest few rows, not its median);
- `stacked`: Fig. 1C (right) draws its two boxes in one column, one above the other; the box is
  then split into objects by rows (runs of inked rows separated by at least 30 blank rows), and
  objects are numbered from the bottom.
"""

from __future__ import annotations

import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_box", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_box.py"))
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)


def boxes(cal, min_width=40, skip_bottom_axis=False):
    ink = cal["ink"]
    r0, r1 = cal["axis_rows"]
    top = max(int(min(cal["ticks"])) - 40, 0)
    bot = int(max(cal["ticks"])) + 10
    col_bot = int(max(cal["ticks"])) - 4 * int(round(cal["axis_width"])) - 6 if skip_bottom_axis else bot
    axis_col = np.polyval(cal["axis_fit"], (r0 + r1) / 2)
    c_start = int(axis_col + cal["axis_width"] + 25)
    sub = ink[top:col_bot, c_start:]
    cols = np.where(sub.sum(axis=0) > 0)[0]
    spans = [(a + c_start, b + c_start) for a, b in B._groups(cols.tolist(), gap=4) if b - a + 1 >= min_width]
    return spans, (top, col_bot if skip_bottom_axis else bot)


def shaded_band(cal, span, rows_range):
    """Rows (top, bottom) of the shaded band of a box: the longest run of rows in which more than
    12% of the middle 80% of the box's columns are ink (stipple, lines or a solid bar), allowing
    gaps of up to 8 rows (the stipple's dot rows leave near-empty rows between them). A whisker
    (a thin vertical line) inks about 8% of a row and the white part of an outlined box none, so
    they end the run; an outline edge or whisker cap touching the band is taken into it."""
    ink = cal["ink"]
    c0, c1 = span
    w = c1 - c0 + 1
    inner = ink[rows_range[0]:rows_range[1], c0 + w // 10: c1 - w // 10 + 1]
    rows = np.where(inner.mean(axis=1) > 0.12)[0]
    if not len(rows):
        return None
    a, b = max(B._groups(rows.tolist(), gap=8), key=lambda g: g[1] - g[0])
    return a + rows_range[0], b + rows_range[0]


def _lines(cal, span, rows_range):
    """Horizontal lines across a box (as in _box.read_box): runs of rows where at least 85% of the
    middle 80% of the columns are ink, at least 40% of the axis line's width tall."""
    ink = cal["ink"]
    c0, c1 = span
    w = c1 - c0 + 1
    inner = ink[rows_range[0]:rows_range[1], c0 + w // 10: c1 - w // 10 + 1]
    line_rows = np.where(inner.mean(axis=1) >= 0.85)[0]
    min_h = max(3, int(round(0.4 * cal["axis_width"])))
    return [(a + rows_range[0], b + rows_range[0]) for a, b in B._groups(line_rows.tolist(), gap=1)
            if b - a + 1 >= min_h]


def _out(cal, s, span, rows_range):
    """The median of one box, anchored on the shaded band.

    The shaded band is the 95% interval of the median of a notched box plot (ref. 17 of the paper,
    Velleman and Hoaglin: median +- 1.58 IQR/sqrt(n)), symmetric about the median, so its centre is
    the median whatever the stipple hides. The value is the horizontal line nearest the band's
    centre when it lies within max(6 px, a tenth of the band's half-height) of it (the median line;
    a collapsed box is one line and its centre); the interval is that line's half-height plus half a
    pixel plus the calibration misfit. Otherwise no line can be told from the stipple at the centre
    and the value is the band's centre, with an interval of 6 px (the stipple dots blur the band's
    ends) plus the misfit. With no band at all, _box.read_box is used as in the first pass.
    """
    band = shaded_band(cal, span, rows_range)
    col = (span[0] + span[1]) / 2
    misfit = cal["misfit"]

    def val(r):
        return float(np.polyval([cal["k"], cal["b"]], r))

    if band is None:
        got = B.read_box(cal, span, rows_range)
        if got is None:
            return {"x": float(s), "y": None, "note": "no median line or shaded band found"}
        y, lo, hi, r, rlo, rhi, note = got
        return {"x": float(s), "y": y, "lo": lo, "hi": hi, "px": [col, r], "px_lo": rlo,
                "px_hi": rhi, "note": note + " (no shaded band)"}
    rc = (band[0] + band[1]) / 2
    bh = (band[1] - band[0] + 1) / 2
    lines = _lines(cal, span, rows_range)
    best = min(lines, key=lambda L: abs((L[0] + L[1]) / 2 - rc)) if lines else None
    if best is not None and abs((best[0] + best[1]) / 2 - rc) <= max(6.0, bh / 10):
        r = (best[0] + best[1]) / 2
        half = (best[1] - best[0] + 1) / 2 + 0.5 + misfit
        note = (f"line {best[1] - best[0] + 1} px thick at the centre of the shaded band "
                f"({abs(r - rc):.0f} px off; band {band[1] - band[0] + 1} px)")
    else:
        r = rc
        half = 6 + misfit
        note = f"no line at the centre of the shaded band ({band[1] - band[0] + 1} px): its centre"
    a, b = val(r - half), val(r + half)
    return {"x": float(s), "y": val(r), "lo": min(a, b), "hi": max(a, b), "px": [col, r],
            "px_lo": r - half, "px_hi": r + half, "note": note}


def read_panel(image, at, ylabels, min_width=40, skip_bottom_axis=False):
    cal = B.calibrate(image, ylabels)
    spans, rows_range = boxes(cal, min_width, skip_bottom_axis)
    out = []
    for s in at:
        i = int(round(float(s)))
        if i < 1 or i > len(spans):
            out.append({"x": float(s), "y": None, "note": f"only {len(spans)} boxes found"})
            continue
        out.append(_out(cal, s, spans[i - 1], rows_range))
    return out


def read_stacked(image, at, ylabels, min_width=40):
    """Boxes drawn in one column: objects split by blank rows, numbered from the bottom."""
    cal = B.calibrate(image, ylabels)
    spans, (top, bot) = boxes(cal, min_width)
    if not spans:
        return [{"x": float(s), "y": None, "note": "no box column found"} for s in at]
    span = max(spans, key=lambda g: g[1] - g[0])
    ink = cal["ink"]
    rows = np.where(ink[top:bot, span[0]:span[1] + 1].any(axis=1))[0] + top
    objs = [g for g in B._groups(rows.tolist(), gap=30) if g[1] - g[0] >= 20]
    objs = sorted(objs, key=lambda g: -g[0])  # bottom first
    out = []
    for s in at:
        i = int(round(float(s)))
        if i < 1 or i > len(objs):
            out.append({"x": float(s), "y": None, "note": f"only {len(objs)} boxes found in the column"})
            continue
        a, b = objs[i - 1]
        out.append(_out(cal, s, span, (a, b + 1)))
    return out
