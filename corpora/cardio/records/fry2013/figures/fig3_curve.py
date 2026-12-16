"""Fig. 3 (p. 5): the solid curve, the power-law fit Cact = 1.30 D0^1.48 as drawn. Axes from the
frame ticks (_common.calibrate). At each x the column is searched for thin dark runs (the curve,
a few pixels thick) inside the frame; runs as tall as a marker are the solid circles and are
skipped."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _common as C  # noqa: E402

XL = [0, 20, 40, 60, 80, 100, 120]
YL = [0, 500, 1000, 1500, 2000]


def read(image, at):
    cal = C.calibrate(image, XL, YL)
    d = cal["d"]
    m = int(cal["width"]) + 3
    out = []
    for x in at:
        col = int(round(C.col_of(cal, x)))
        if not (cal["left"] + m <= col <= cal["right"] - m):
            out.append({"x": x, "y": None, "note": "on the frame line"})
            continue
        runs = [(r, n) for r, n in C._runs(d[int(cal["top"]) + m:int(cal["bottom"]) - m, col])
                if n <= 15]
        if len(runs) != 1:
            out.append({"x": x, "y": None, "note": f"{len(runs)} thin runs in the column"})
            continue
        r, n = runs[0]
        row = r + int(cal["top"]) + m
        epx = n / 2 + cal["ymis"] + 1
        y = C.val_y(cal, row)
        lo, hi = sorted([C.val_y(cal, row + epx), C.val_y(cal, row - epx)])
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(col), float(row)], "px_lo": float(row - epx), "px_hi": float(row + epx),
                    "note": f"curve line {n} px thick"})
    return out
