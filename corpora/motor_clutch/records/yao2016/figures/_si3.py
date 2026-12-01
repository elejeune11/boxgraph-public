"""Supplementary Fig. 3 (p. 13): mean number of refolded domains against holding time (log axis) for
R1-R2 (a), R4-R6 (b), R7-R8 (c) and R9-R12 (d), held at 1-5 pN: open circles with SEM error bars and
fitted lines, one colour per force (legend: 1 pN blue, 2 pN orange-red, 3 pN yellow, 4 pN purple,
5 pN green). The figure is a raster image (about 6 px per source pixel at 1200 dpi).

Calibration: the y axis line on the left and the x axis line at the bottom (_common.axis_lines, dark
below 120). y: the inward ticks found on the y axis line (bottom first) are matched to the printed
labels beside them; ticks hidden under circles or at the corner are not found, and a mark of a line
touching the axis is not a tick (the PANELS table says which found ticks carry which label). x: the
two ticks on the x axis line are the printed 10^0 and 10^2 (no other ticks are drawn), fitted in
log10 (two points: no misfit can be computed; the tick centres are good to about 3 px, the raster's
half pixel). Points and error bars: see _points (ring radius 21 px; only the part of the image left of
the x axis line's right end, so the legend's circles are not read; positions good to 3 px, half a
source pixel).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
import _points  # noqa: E402

COLOURS = {"1": (12, 116, 188), "2": (212, 84, 36), "3": (236, 180, 36), "4": (124, 52, 140),
           "5": (116, 172, 68)}
# for each panel: (index of a found y tick, bottom first) -> printed label
PANELS = {
    "a": {0: 0.5, 1: 1.0, 2: 1.5, 3: 2.0},
    "b": {0: 0.0, 1: 0.5, 2: 1.0, 3: 1.5, 4: 2.0, 5: 2.5, 6: 3.0, 7: 3.5},
    "c": {0: 0.0, 2: 0.5, 3: 1.0, 4: 1.5},   # found tick 1 is the green line touching the axis
    "d": {1: 1.0, 2: 2.0, 3: 3.0, 4: 4.0},   # found tick 0 is the green line touching the axis
}


def read(img, panel, force):
    dark = C.dark_mask(img, 120)
    ycol, xrow = C.axis_lines(dark)
    lw = ycol[1] - ycol[0] + 1
    yt = C.ticks_y(dark, ycol, xrow, 4, max_len=5 * lw)
    xt = C.ticks_x(dark, xrow, ycol, 4, max_len=5 * lw, skip=lw)
    m = PANELS[panel]
    if len(xt) != 2 or max(m) >= len(yt):
        raise RuntimeError(f"x ticks {xt}, y ticks {yt}")
    ycal = C.Cal([yt[i] for i in sorted(m)], [m[i] for i in sorted(m)])
    xcal = C.Cal(xt, [1.0, 100.0], "log10")
    xs = C.runs(dark[xrow[0]:xrow[1] + 1].mean(axis=0) > 0.8)
    x_end = max(e for s, e in xs)
    box = (ycol[1] + 2, 0, x_end, xrow[0] - 2)
    others = [c for k, c in COLOURS.items() if k != force]
    return _points.read_series(img, xcal, ycal, COLOURS[force], others, 21.0, box, tol=50.0, gap=8,
                               band=3, err_px=3.0, label=f"{force} pN")
