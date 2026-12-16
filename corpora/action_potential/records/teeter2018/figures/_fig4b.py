"""Fig. 4b (p. 8): explained variance against the time window Delta t, one small panel per
example cell (rows: Htr3a 474637203, Ctgf 512322162) and GLIF level (columns 1-5). Each panel
has a black line (EV_D, the data against itself), a thin blue line (EV_DM, model against data)
and a thick red line (their ratio, SI Eq. 42). The lines are polylines with vertices at
Delta t = 1, 4, 10 and 20 ms (read off the image: the kinks sit on those x positions).

Calibration, from the image only (each panel separately, at 1600 dpi):
- the black frame: left and right frame lines are the longest black columns in each half,
  the bottom frame line the longest black row in the lower half;
- y: the inward tick marks on the right frame line (four of them, clear of the curves) are
  matched to the printed labels 70, 80, 90, 100 (%), and the bottom frame line, which the label
  60 sits beside, to 60; a straight line is fitted and its misfit widens every interval;
- x: the left frame line is 0 ms, the right one 20 ms, and the three inward ticks on the bottom
  frame line 5, 10, 15 ms (printed below the bottom row of panels).

Reading: a curve's colour mask (black; red (222, 44, 42) or blue (65, 87, 168), tolerance 40)
inside the frame; at each vertex, each neighbouring straight segment is fitted column by
column (columns from 10 px to 80% of the way to the next vertex) and extrapolated to the
vertex, as in _lib.vertex. A vertex outside the frame (the curve is clipped at 60%) or hidden
under the thick red line is not read.
"""

from __future__ import annotations

import importlib.util
import os

_s = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

VERTICES = [1.0, 4.0, 10.0, 20.0]
COLORS = {"data": "black", "pair": (65, 87, 168), "ratio": (222, 44, 42)}
MINRUN = {"data": 5, "pair": 5, "ratio": 20}


def calibrate(image):
    blk = L.mask_black(image, 90)
    H, W = blk.shape
    la = L.vaxis(blk, (0, W // 2), pick="first")
    ra = L.vaxis(blk, (W // 2, W), pick="last")
    ba = L.haxis(blk, (H // 2, H), pick="last")
    r0, r1 = ra["rows"]
    inner = [r for r, n in ra["out"] if r0 + 30 < r < ba["r0"] - 30]
    if len(inner) > 4:  # a curve meeting the frame line looks like a tick: keep the even ones
        inner = L.D.regular_ticks(inner)
    if len(inner) != 4:
        raise L.D.CalibrationError(f"right-frame ticks {inner}, expected 4")
    marks = [(ba["row"], 60.0)] + list(zip(sorted(inner, reverse=True), [70.0, 80.0, 90.0, 100.0]))
    y_axis = L.D.Axis("linear", marks)
    xin = [c for c, n in ba["up"] if la["c1"] + 30 < c < ra["c0"] - 30]
    if len(xin) > 3:  # a curve leaving through the bottom frame line: keep the even ticks
        step = (ra["col"] - la["col"]) / 4
        xin = [c for c in xin if abs((c - la["col"]) / step - round((c - la["col"]) / step)) < 0.05]
    if len(xin) != 3:
        raise L.D.CalibrationError(f"bottom ticks {xin}, expected 3")
    x_axis = L.D.Axis("linear", list(zip([la["col"]] + sorted(xin) + [ra["col"]], [0.0, 5.0, 10.0, 15.0, 20.0])))
    box = (la["c1"] + 1, r0 + ra["width"] + 1, ra["c0"] - 1, ba["r0"] - 1)
    return x_axis, y_axis, box


def read_curve(image, at, which):
    x_axis, y_axis, box = calibrate(image)
    col = COLORS[which]
    m = L.mask_black(image, 90) if col == "black" else L.mask_color(image, col, 40)
    if col == "black":  # the frame is black too: keep the interior only
        c0, r0, c1, r1 = box
        m[:, : c0 + 4] = False
        m[:, c1 - 3:] = False
        m[: r0 + 3, :] = False
        m[r1 - 3:, :] = False
    out = []
    xm = L.misfit(x_axis)
    vx = [x_axis.to_pixel(v) for v in [0.0] + VERTICES]
    for s in at:
        x = float(s)
        c = x_axis.to_pixel(x)
        i = VERTICES.index(x) + 1
        left = c - vx[i - 1]
        right = (vx[i + 1] - c) if i + 1 < len(vx) else 0.0
        fits = []
        for sgn, dist in ((-1, left), (1, right)):
            far = int(0.8 * dist)
            if far < 40:
                continue
            # one side at a time: the other side is cut off by narrowing the box
            if sgn < 0:
                b = (box[0], box[1], int(c) + 1, box[3])
            else:
                b = (int(c), box[1], box[2], box[3])
            v = L.vertex(m, c, b, near=10, far=far, min_run=MINRUN[which])
            if v is not None:
                fits.append(v)
        if not fits:
            out.append({"x": x, "y": None, "note": "curve not visible next to this vertex (clipped or hidden)"})
            continue
        rows = [f[0] for f in fits]
        row = sum(rows) / len(rows)
        spread = (max(rows) - min(rows)) / 2
        half = spread + max(f[1] for f in fits)
        if not (box[1] <= row <= box[3]):
            out.append({"x": x, "y": None, "note": "vertex outside the plotted range"})
            continue
        note = f"{len(fits)} side(s); sides agree within {2 * spread:.1f} px; x misfit {xm:.1f} px"
        out.append(L.reading(x, y_axis, row, half, c, note=note))
    return out
