"""Fig. 5d (p. 6): mean number of refolded domains of R9-R12 against holding time (log axis) at
1-5 pN: open circles with SEM error bars, and fitted lines, one colour per force (legend: 1 pN blue,
2 pN green, 3 pN red, 4 pN cyan, 5 pN purple).

Calibration (_common.calibrate): the y axis line on the left with inward ticks matched bottom-up to
the printed 1, 2, 3, 4 (the 0 tick is hidden under a circle); the x axis line with inward ticks matched
left to right to 1, 2, ..., 9, 10 and 100 (the printed 10^0 and 10^2 are the long ticks; the short
ones between are the log axis's minor ticks 2-9 and its decade 10; no ticks are drawn between 10 and
100), fitted in log10. Points and error bars: see _points (ring radius 16 px at 1200 dpi, stroke 10 px, as measured on a
cyan circle).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
import _points  # noqa: E402

COLOURS = {"1": (60, 84, 164), "2": (12, 132, 68), "3": (236, 36, 36), "4": (28, 188, 188),
           "5": (164, 60, 148)}


XLABELS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 100]


def read(img, force):
    dark = C.dark_mask(img)
    ycol, xrow = C.axis_lines(dark)
    lw = ycol[1] - ycol[0] + 1
    # the 10^0 tick stands 2 line widths from the y axis line: search from just past it; a tick is
    # shorter than 5 line widths (the right frame line is not a tick)
    xt = C.ticks_x(dark, xrow, ycol, 4, max_len=5 * lw, skip=lw)
    yt = C.ticks_y(dark, ycol, xrow, 4, max_len=5 * lw)
    if len(xt) != len(XLABELS) or len(yt) != 4:
        raise RuntimeError(f"x ticks {xt}, y ticks {yt}")
    xcal, ycal = C.Cal(xt, XLABELS, "log10"), C.Cal(yt, [1.0, 2.0, 3.0, 4.0])
    H, W = img.shape[:2]
    box = (ycol[1] + 2, 0, W, xrow[0] - 2)
    others = [c for k, c in COLOURS.items() if k != force]
    return _points.read_series(img, xcal, ycal, COLOURS[force], others, 16.0, box, label=f"{force} pN")
