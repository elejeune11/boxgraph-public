"""Fig. 5 (p. 9): median explained variance against GLIF level, one polyline per group.

Calibration: the black plot frame; y ticks are the inward marks on the left frame line,
matched to the printed labels 50 ... 100 (%); x: the left frame line is GLIF1, the right one
GLIF5, and the inward tick marks on the bottom frame line GLIF2-GLIF4 (checked to be evenly
spaced with the frame lines). A line is read at each level as in _lib.vertex, by its colour:
the thick ones are told from the thin ones by their run length per column (>= 18 px at 900 dpi,
the thin lines are about 9 px).
"""

from __future__ import annotations

import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def calibrate(image, ylabels, nx=5):
    blk = L.mask_black(image, 90)
    H, W = blk.shape
    ya = L.vaxis(blk, (0, W // 2), pick="first")
    ra = L.vaxis(blk, (W // 2, W), pick="last")
    xa = L.haxis(blk, (H // 2, H), pick="last")
    y_axis = L.fit_axis([r for r, _ in ya["in"]], ylabels[::-1])
    inner = [c for c, _ in xa["up"] if ya["c1"] + 20 < c < ra["c0"] - 20]
    marks = [ya["col"]] + sorted(inner) + [ra["col"]]
    if len(marks) != nx:
        inner = L.D.regular_ticks(marks)
        marks = inner
    if len(marks) != nx:
        raise L.D.CalibrationError(f"x marks {marks}, expected {nx}")
    x_axis = L.D.Axis("linear", list(zip(marks, range(1, nx + 1))))
    box = (ya["c1"] + 1, min(ya["rows"][0], ra["rows"][0]) + ya["width"] + 2, ra["c0"] - 1, xa["r0"] - 2)
    return x_axis, y_axis, box


def read_line(image, at, color, min_run, ylabels=("50", "60", "70", "80", "90", "100")):
    x_axis, y_axis, box = calibrate(image, list(ylabels))
    m = L.mask_black(image, 90) if color == "black" else L.mask_color(image, color, 60)
    out = []
    xmis = L.misfit(x_axis)
    for s in at:
        x = float(s)
        col = x_axis.to_pixel(x)
        v = L.vertex(m, col, box, near=40, far=160, min_run=min_run)
        if v is None:
            out.append({"x": x, "y": None, "note": "line not found next to this level"})
            continue
        row, half, note = v
        out.append(L.reading(x, y_axis, row, half, col, note=note + f"; x misfit {xmis:.1f} px"))
    return out


def read_thin(image, at, color, ylabels=("50", "60", "70", "80", "90", "100")):
    """A thin line (about 9 px at 900 dpi) of one flat colour: an exact-colour mask
    (tolerance 20, so anti-aliased edges and neighbouring named colours drop out), runs of
    at least 3 px, segments sampled 40-300 px from the vertex (other lines drawn on top
    hide parts of it)."""
    x_axis, y_axis, box = calibrate(image, list(ylabels))
    m = L.mask_color(image, color, 20)
    out = []
    xmis = L.misfit(x_axis)
    for s in at:
        x = float(s)
        col = x_axis.to_pixel(x)
        v = L.vertex(m, col, box, near=40, far=300, min_run=3)
        if v is None:  # hidden under a thick line near the level: use the whole segment
            v = L.vertex(m, col, box, near=40, far=600, min_run=3)
        if v is None:
            out.append({"x": x, "y": None, "note": "line not found next to this level"})
            continue
        row, half, note = v
        out.append(L.reading(x, y_axis, row, half, col, note=note + f"; x misfit {xmis:.1f} px"))
    return out
