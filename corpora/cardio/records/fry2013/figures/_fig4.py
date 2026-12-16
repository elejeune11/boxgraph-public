"""Fig. 4 (p. 8): stacked bars, number of vessels. Seven bars, left to right as labelled under
them: Control, Dilated, Combined (experimental observations), M0 = 1, 2, 4, 8 (model, flowing
vessels). Each bar is black (arterioles) below and grey (capillaries) above, outlined in black.

The y axis is calibrated from the frame ticks (0 to 120 in steps of 20). Bars are the wide dark
runs just above the bottom frame line, taken left to right. In each bar's centre column, going
up from the bottom: the black arteriole part, then the grey capillary part, then the bar's top
outline. The total is the centre of that top outline; the arteriole count is the top edge of the
black part, moved down by half the outline thickness (the outline is centred on the value).
Interval: half the outline thickness plus the calibration misfit plus one pixel.
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _common as C  # noqa: E402

YL = [0, 20, 40, 60, 80, 100, 120]


def _calibrate(image):
    d = C.dark(image)
    left, right, top, bottom, width = C.frame(d)
    yt = C.ticks_left(d, left, width, top, bottom)
    ya, yb, ym = C.fit_axis(sorted(yt, reverse=True), YL)
    return {"d": d, "g": image.astype(float).mean(axis=2), "left": left, "right": right, "top": top,
            "bottom": bottom, "width": width, "ya": ya, "yb": yb, "ymis": ym}


def _bars(cal):
    r = int(cal["bottom"] - cal["width"] - 40)
    return [c for c, n in C._runs(cal["d"][r, int(cal["left"]) + 10:int(cal["right"]) - 10]) if n > 100]


def read(image, at, bar_of, part):
    """bar_of: printed x value -> bar number (1-based, left to right); part: 'total' or 'arterioles'."""
    cal = _calibrate(image)
    centres = [c + int(cal["left"]) + 10 for c in _bars(cal)]
    out = []
    for x in at:
        k = bar_of.get(float(x))
        if k is None or k > len(centres):
            out.append({"x": x, "y": None, "note": f"no bar for this x ({len(centres)} bars found)"})
            continue
        col = int(round(centres[k - 1]))
        g = cal["g"][:, col]
        row = int(cal["bottom"] - cal["width"] - 5)
        while row > cal["top"] and g[row] < 100:  # black part
            row -= 1
        black_top = row + 1
        while row > cal["top"] and 100 <= g[row] < 230:  # grey part
            row -= 1
        o1 = row
        while row > cal["top"] and g[row] < 100:  # top outline
            row -= 1
        o0 = row + 1
        t = o1 - o0 + 1
        if part == "total":
            prow = 0.5 * (o0 + o1)
        else:
            prow = black_top + 0.5 * t
        epx = 0.5 * t + cal["ymis"] + 1
        y = cal["ya"] + cal["yb"] * prow
        lo, hi = sorted([cal["ya"] + cal["yb"] * (prow + epx), cal["ya"] + cal["yb"] * (prow - epx)])
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [float(col), float(prow)],
                    "px_lo": float(prow - epx), "px_hi": float(prow + epx),
                    "note": f"bar {k} of {len(centres)}, {part}; outline {t} px"})
    return out
