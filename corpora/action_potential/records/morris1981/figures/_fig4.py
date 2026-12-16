"""Fig. 4 (PDF p. 7): measured voltage records, fourteen framed panels (ai-aiii, bi-biv, ci-cvi), one
trace each.

Calibration (_meas.calibrate): the frame's left side is the V axis, its bottom side the time axis.
Ticks point into the frame: every 5 mV on the left side (labels 20, 0, -20, -40; the bottom side is
at the labelled -40), and on the bottom side every `step` ms from the left side, which is t = 0.
The time labels are printed under the bottom panel of each column only (aiii for ai-aiii, biv for
bi-biv) and under each of ci-cvi; the panels of one column have the same frame (same left and right
edges, same tick positions), so the unlabelled panels take the step of the labelled panel below
them, and every tick position is still found in the panel's own image.

The trace: ink inside the frame, after erasing a band of one tick length plus two line widths
along all four sides (frame lines and ticks), split into connected components; components that are
wide (> 4% of the inner width) or tall (> 25% of the inner height) are the trace, the rest are
letters, arrowheads and specks. A value at x is the centre of the one run of trace ink in that
column (+-1 column); columns with no run or more than one, and runs taller than 6 line widths (the
flanks of a spike), are not read. Interval as in _lib.read_runs: half the difference between the
run and the line width (the lower quartile of the run heights over the panel), + 1.5 px, + the y
calibration misfit, + the local slope times the x misfit.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("_meas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_meas.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
L = _m.L

Y_TICKS = (-40.0, 5.0)


def _frame(cal):
    ink = cal["ink"]
    c0, r0, c1, r1 = cal["box"]
    lw = cal["lw"]
    # top side: the row in the upper fifth of the box with the most ink across the box width
    band = ink[r0: r0 + max((r1 - r0) // 5, 5), c0:c1].sum(axis=1)
    top = r0 + int(np.argmax(band))
    # right side: the column in the right 5% of the box with the longest vertical ink
    cols = range(max(c1 - max((c1 - c0) // 20, 5), c0), c1 + 1)
    right = max(cols, key=lambda c: ink[top:r1, min(c, ink.shape[1] - 1)].sum())
    return top, right


def trace_mask(cal):
    ink = cal["ink"]
    lw = cal["lw"]
    c0, r0, c1, r1 = cal["box"]
    top, right = _frame(cal)
    m = 2 * lw + cal["tl"]
    rr0, rr1 = top + m, r1 - 2 * lw
    cc0, cc1 = c0 + 2 * lw, right - m
    inner = np.zeros_like(ink)
    inner[rr0:rr1, cc0:cc1] = ink[rr0:rr1, cc0:cc1]
    lab, n = ndimage.label(inner, structure=np.ones((3, 3)))
    keep = np.zeros_like(inner)
    W, H = cc1 - cc0, rr1 - rr0
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        w = sl[1].stop - sl[1].start
        h = sl[0].stop - sl[0].start
        if w > 0.04 * W or h > 0.25 * H:
            keep |= lab == i
    return keep, (cc0, rr0, cc1, rr1)


def read_panel(image, at, step):
    xt = (0.0, float(step))
    cal = _m.calibrate(image, xt, Y_TICKS, "right", "above", fill=0.5, tick_min=16)
    keep, (cc0, rr0, cc1, rr1) = trace_mask(cal)
    # line width: the lower quartile of the run heights over the panel (most columns cross the
    # trace on a slope, which lengthens the run; the flattest crossings give the width)
    hs = [b - a for c in range(cc0 + 2, cc1 - 2, 5) for a, b in L.col_runs(keep, c)]
    lw = float(np.percentile(hs, 25)) if hs else float(cal["lw"])
    out = []
    for x in at:
        x = float(x)
        col = (x - cal["xi"]) / cal["xs"]
        c = int(round(col))
        if c < cc0 + 1 or c > cc1 - 2:
            out.append({"x": x, "y": None, "note": "outside the inner frame"})
            continue
        rr = L.col_runs(keep, c)
        if len(rr) != 1:
            out.append({"x": x, "y": None, "note": f"{len(rr)} runs of trace ink in the column"})
            continue
        a, b = rr[0]
        if b - a > 6 * lw:
            out.append({"x": x, "y": None, "note": f"run {b - a} px: a near-vertical stroke"})
            continue
        row = (a + b - 1) / 2.0
        nb = []
        for kk in (c - 6, c + 6):
            r2 = L.col_runs(keep, kk)
            if r2:
                nb.append(min(((p + q - 1) / 2.0 for p, q in r2), key=lambda z: abs(z - row)))
        slope = abs(nb[1] - nb[0]) / 12.0 if len(nb) == 2 else 0.0
        e = abs(lw - (b - a)) / 2.0 + 1.5 + cal["ymis"] + slope * cal["xmis"]
        y = cal["yi"] + cal["ys"] * row
        lo, hi = sorted((cal["yi"] + cal["ys"] * (row + e), cal["yi"] + cal["ys"] * (row - e)))
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [col, row],
                    "px_lo": row - e, "px_hi": row + e,
                    "note": f"run {b - a} px; line {lw:.0f} px; {abs(cal['ys']):.4f} mV/px; "
                            f"misfit x {cal['xmis']:.1f} px, y {cal['ymis']:.1f} px"})
    return out
