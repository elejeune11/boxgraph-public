"""Shared reading code for the bar charts of Fig. 3 E and 3 G (raster images embedded in
the PDF; one source pixel is about 5 px in a 1500-dpi rendering).

The y axis and its labels are calibrated with _box.py (the longest dark vertical line in the
left half; tick marks just left of it, matched to the printed labels by their spacing; a
straight line fitted; its worst residual is the misfit).

Bars: a reading file names each bar's fill colour (RGB) and the order of the bars to keep.
A bar is a run of at least `min_w` adjacent columns in which pixels of that colour (within
`tol`) reach down to within 15 px of the x axis line; legend swatches, which do not touch the
axis, are left out. Its top is read in the columns at 25% and 75% of its width (away from
the error-bar stem): the first non-white pixel above the fill, plus half the dark outline if
the bar has one; the value is at the outline's centre (or the fill's edge). Its 95% interval
is half the outline plus one source pixel plus the misfit.

A fill given with the flag "segment" is the lowest segment of a stacked bar (Fig. S5 B):
its top is where that colour ends, scanning up from just above the axis, and it has no
error bars.

Error bars: from the bar top the dark stem in the bar's centre column (within 4 px) is
followed upward, bridging gaps of up to `gap` px; its end is the centre of the cap if a cap
(a run wider than 2.5 stems) shows, else the last stem row. The lower end is looked for as a
dark stem inside a light fill; if hidden (dark fill) it is taken as the mirror of the upper
end, and the reading says so. Each end is widened by one source pixel plus the misfit for
the outer interval.
"""

import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("thievessen2013_box", Path(__file__).with_name("_box.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

SRC = 5.0


def _runs(v):
    return B._runs(v)


def read_bars(image, y_labels, fills, tol=25, min_w=80, gap=10, axis_level=95):
    """fills: list of (x value, (R, G, B)) in left-to-right order of the bars to read; bars of
    the same colour are taken in left-to-right order."""
    a = np.asarray(image, dtype=float)[..., :3]
    g = a.mean(axis=2)
    spread = a.max(axis=2) - a.min(axis=2)
    black = (g < axis_level) & (spread < 40)  # axis line and ticks (lighter in some panels)
    black[:, int(0.3 * black.shape[1]):] = False  # the y axis is in the left part; bar outlines are not
    ycols, xrows, ylim = B.axes(black)
    ka, kb, misfit, _ = B.calibrate(black, ycols, ylim, y_labels)
    H, W = g.shape
    ax_row = xrows[0]
    dark = (g < 130) & (spread < 60)
    used = {}
    out = []
    for spec in fills:
        xval, rgb = spec[0], spec[1]
        t = spec[2] if len(spec) > 2 else tol  # a colour that varies more in the JPEG
        m = np.abs(a - np.array(rgb, dtype=float)).max(axis=2) < t
        m[:, :ycols[1] + 3] = False
        touch = m[ax_row - 20:ax_row - 8, :].all(axis=0)  # above the blurred edge of the axis line
        bars = [(s, e) for s, e in _runs(touch) if e - s >= min_w]
        k = used.get(tuple(rgb), 0)
        if k >= len(bars):
            out.append({"x": xval, "y": None, "note": f"no bar of colour {rgb} found (number {k + 1})"})
            continue
        used[tuple(rgb)] = k + 1
        s, e = bars[k]
        c = (s + e - 1) / 2
        tops, ths = [], []
        dark_fill = float(np.mean(rgb)) < 130  # a dark fill: no outline to tell apart
        segment = len(spec) > 3 and spec[3] == "segment"  # the lowest segment of a stacked bar
        for col in (int(s + 0.25 * (e - s)), int(s + 0.75 * (e - s))):
            r = ax_row - 2
            if segment:
                r = ax_row - 10  # above the blurred axis line
                while r > 0 and m[r - 1, col]:
                    r -= 1
                tops.append(r - 0.5)  # the boundary with the next segment
                ths.append(0)
                continue
            while r > 0 and g[r - 1, col] < 235:
                r -= 1
            th = 0
            while not dark_fill and dark[r + th, col] and th < 20:
                th += 1
            tops.append(r)
            ths.append(th)
        top = float(np.mean(tops))
        th = float(np.mean(ths))
        row = top + th / 2
        half = th / 2 + SRC + misfit / abs(ka)
        y = ka * row + kb
        lo, hi = sorted((ka * (row + half) + kb, ka * (row - half) + kb))
        rec = {"x": xval, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [float(c), float(row)]}
        note = [f"bar columns {s}-{e}, outline {th:.0f} px"]
        # upper error bar
        cols = slice(int(c) - 4, int(c) + 5)
        r, last, miss = int(top) - 1, None, 0
        while r > 0:
            if dark[r, cols].any():
                last, miss = r, 0
            else:
                miss += 1
                if miss > gap:
                    break
            r -= 1
        if segment:
            note.append("lowest segment of a stacked bar: its boundary with the next segment; no error bars")
        elif last is not None and top - last > 6:
            stem_w = max(1, int(dark[int((last + top) / 2), int(c) - 10:int(c) + 11].sum()))
            cap = []
            for rr in range(last, min(int(top), last + 25)):
                w = 0
                for s2, e2 in _runs(dark[rr, int(c) - 60:int(c) + 61]):
                    if s2 <= 60 <= e2:
                        w = e2 - s2
                if w > 2.5 * stem_w:
                    cap.append(rr)
                elif cap:
                    break
            up = (min(cap) + max(cap)) / 2 if cap else float(last)
            note.append("upper end at cap" if cap else "upper end at stem end")
            # lower end: a dark stem inside the bar, below its top edge
            r, low, miss = int(row + th), None, 0
            while r < ax_row - 2:
                if dark[r, cols].any() and not dark[r, int(s) + 3:int(s) + 8].any():
                    low, miss = r, 0
                else:
                    miss += 1
                    if miss > gap:
                        break
                r += 1
            if low is not None and low - row > 8:
                capl = []
                for rr in range(low, max(int(row), low - 25), -1):
                    w = 0
                    for s2, e2 in _runs(dark[rr, int(c) - 60:int(c) + 61]):
                        if s2 <= 60 <= e2:
                            w = e2 - s2
                    if w > 2.5 * stem_w:
                        capl.append(rr)
                    elif capl:
                        break
                down = (min(capl) + max(capl)) / 2 if capl else float(low)
                note.append("lower end read inside the bar")
            else:
                down = 2 * row - up
                note.append("lower end hidden in the bar: taken as the mirror of the upper")
            eh = SRC + misfit / abs(ka)
            rec.update(bar_hi=float(ka * up + kb), bar_lo=float(ka * down + kb),
                       bar_hi_outer=float(ka * (up - eh) + kb), bar_lo_outer=float(ka * (down + eh) + kb),
                       px_lo=float(up), px_hi=float(down))
        elif not segment:
            note.append("no error bar above the bar")
        rec["note"] = "; ".join(note) + f"; misfit {misfit:.3g}"
        out.append(rec)
    return out
