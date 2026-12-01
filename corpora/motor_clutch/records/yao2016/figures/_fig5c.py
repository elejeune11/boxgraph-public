"""Fig. 5c (p. 6): ln k of R3 unfolding (blue) and refolding (red) against force.

Calibration (see _common): the y axis line on the left with inward ticks matched bottom to top to
the printed 0, 1, 2, 3, 4, 5 (the -1 label sits on the corner and is not used); the x axis line with
inward ticks matched left to right to 4, 5, 6, 7 (the 3 label is the corner).
Points: open circles of the series colour found by ring matching (radius 17 px at 1200 dpi);
a circle partly hidden under the other series' line or the legend frame still counts.
Lines: the thick fitted line of the series colour, its centre in the column of each requested force,
after removing the thin circle strokes. Values are returned as rates k = exp(ln k) in 1/s.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

COLOURS = {"red": (215, 84, 39), "blue": (14, 115, 185)}


def _cal(img):
    return C.calibrate(img, [4.0, 5.0, 6.0, 7.0], [0.0, 1.0, 2.0, 3.0, 4.0, 5.0])


def points(img, colour):
    cal = _cal(img)
    own = C.color_mask(img, COLOURS[colour])
    other = C.color_mask(img, COLOURS["blue" if colour == "red" else "red"])
    occ = C.thick_only(other, 8) | cal["dark"]   # the other series' fitted line and the legend frame
    H, W = own.shape
    box = (cal["ycol"][1] + cal["lw"], 0, W, cal["xrow"][0])
    rings = C.find_rings(own, occ, 17.0, own_min=0.6, box=box)
    xs, ys = cal["x"], cal["y"]
    dpx = 2.0 + ys.misfit
    out = []
    for g in rings:
        lnk = ys.val(g["row"])
        d = abs(ys.b) * dpx
        out.append({"x": float(xs.val(g["col"])), "y": math.exp(lnk), "lo": math.exp(lnk - d),
                    "hi": math.exp(lnk + d), "px": [g["col"], g["row"]],
                    "px_lo": g["row"] + dpx, "px_hi": g["row"] - dpx,
                    "note": f"{colour} circle, ring score {g['score']:.2f} ({g['own']:.2f} own colour); "
                            f"ln k = {lnk:.3f}; {C.cal_note(cal)}"})
    return sorted(out, key=lambda d: d["x"])


def line(img, colour, at):
    cal = _cal(img)
    own = C.color_mask(img, COLOURS[colour])
    xs, ys = cal["x"], cal["y"]
    out = []
    for x in at:
        col = int(round(xs.pix(x)))
        rr = C.thick_line_rows(own, col, 8)
        rr = [r for r in rr if r[1] >= 4]
        if len(rr) != 1:
            out.append({"x": x, "y": None, "note": f"{colour} line: {len(rr)} thick runs in the column"})
            continue
        row, half = rr[0]
        dpx = 2.0 + ys.misfit
        lnk = ys.val(row)
        d = abs(ys.b) * dpx
        out.append({"x": x, "y": math.exp(lnk), "lo": math.exp(lnk - d), "hi": math.exp(lnk + d),
                    "px": [col, row], "px_lo": row + dpx, "px_hi": row - dpx,
                    "note": f"{colour} line centre, run of {2 * half:.0f} px; ln k = {lnk:.3f}; {C.cal_note(cal)}"})
    return out
