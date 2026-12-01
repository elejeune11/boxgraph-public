"""Fig. 5e (p. 6): force-dependent refolding rates of the talin sub-segments (crosses with 95 % CI
error bars, at 1-5 pN; R3 at constant forces 3.5-6.3 pN) and the Arrhenius-law fits (solid lines),
log y axis. Legend colours: R1-R2 fast blue, R1-R2 slow orange-red, R3 black, R4-R6 fast yellow,
R4-R6 slow purple, R7-R8 green, R9-R12 dark red.

Calibration (_common): the y axis line on the left with inward ticks matched bottom-up to the printed
10^-5 and 10^0 (fitted in log10; two ticks, so no misfit can be computed); the x axis line with inward
ticks matched left to right to 2, 4, 6 (the 0 label is the corner).
Lines: in the column of each requested force, the centre of the thick run of the series colour after
thin strokes (error bars, cross arms) are removed (_common.thick_line_rows, 6 px); positions between
the measured forces are chosen so no cross or error bar of the colour stands in the column. The black
R3 line is the topmost thick black run (the legend frame lies below it). Interval: 2 px plus misfit.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

COLOURS = {"R1R2_fast": (4, 116, 188), "R1R2_slow": (220, 84, 28), "R3": None,
           "R4R6_fast": (236, 180, 36), "R4R6_slow": (124, 44, 140), "R7R8": (116, 172, 52),
           "R9R12": (164, 20, 44)}


def _cal(img):
    return C.calibrate(img, [2.0, 4.0, 6.0], [1e-5, 1.0], yscale="log10", min_len=4)


def line(img, series, at):
    cal = _cal(img)
    rgb = COLOURS[series]
    mask = C.dark_mask(img) if rgb is None else C.color_mask(img, rgb, 50)
    xs, ys = cal["x"], cal["y"]
    out = []
    for x in at:
        col = int(round(xs.pix(x)))
        rr = [r for r in C.thick_line_rows(mask, col, 6) if r[1] >= 3 and r[0] < cal["xrow"][0] - 3]
        if rgb is None:
            rr = rr[:1]
        if len(rr) != 1:
            out.append({"x": x, "y": None, "note": f"{series} line: {len(rr)} thick runs in the column"})
            continue
        row, half = rr[0]
        d = 2.0 + ys.misfit
        out.append({"x": x, "y": ys.val(row), "lo": ys.val(row + d), "hi": ys.val(row - d), "px": [col, row],
                    "px_lo": row + d, "px_hi": row - d,
                    "note": f"{series} line centre, run of {2 * half:.0f} px; log10 k = {math.log10(ys.val(row)):.3f}; "
                            f"{C.cal_note(cal)}"})
    return out
