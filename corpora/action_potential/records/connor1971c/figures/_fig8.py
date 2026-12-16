"""Fig. 8 (p. 16): firing frequency (spikes/sec) against stimulus current (nA), for the exemplar
cell (open circles) and the model (filled circles). A straight line is drawn through the points.

Calibration (see _cs.py): the y axis is the frame's left side, at 0 nA; x ticks below the axis at
1 ... 8 nA (labels printed at 2, 4, 6, 8; the others evenly between); y ticks left of the axis at
1 ... 5 spikes/sec (an unlabelled tick at the axis's top end is left out by the best fit).

Markers, inside the frame (axes and their ticks removed):
- filled circles: ink farther than 0.62 of the largest ink-to-paper distance from the paper (a
  disc's core; the drawn line is too thin to have such a core), one group per disc; the centre
  is the group's centroid;
- open circles: enclosed paper regions (holes) that are round (bounding box about square, filling
  at least 55% of its circle) and smaller than 1% of the crop; the centre is the hole's centroid.
A marker's value is its centre; its 95% interval is a quarter of the marker's own radius plus the
y misfit (the centre of a round mark is found to well within its radius); x is read the same way
and reported as the marker's x.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_cs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cs.py"))
_cs = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_cs)


def markers(image):
    cal = _cs.calibrate(image, [1, 2, 3, 4, 5, 6, 7, 8], [1, 2, 3, 4, 5], x_skip_yaxis=True)
    ink = _cs.line_mask(cal, fill_max=0)  # axes removed, holes kept open
    c0, c1 = cal["yband"]
    ink[:, : c1 + 1] = False
    edt = ndi.distance_transform_edt(ink)
    core, n = ndi.label(edt > 0.62 * edt.max())
    filled = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(core == i)
        rad = float(edt[rr, cc].max()) / 0.62 if rr.size else 0.0
        filled.append((float(cc.mean()), float(rr.mean()), rad))
    holes = ndi.binary_fill_holes(ink) & ~ink
    hl, nh = ndi.label(holes)
    opened = []
    for i in range(1, nh + 1):
        rr, cc = np.nonzero(hl == i)
        h, w = rr.max() - rr.min() + 1, cc.max() - cc.min() + 1
        if rr.size > 0.01 * ink.size or abs(h - w) > 0.3 * max(h, w) or rr.size < 0.55 * np.pi * h * w / 4:
            continue
        opened.append((float(cc.mean()), float(rr.mean()), max(h, w) / 2.0))
    return cal, sorted(filled), sorted(opened)


def read_kind(image, kind):
    cal, filled, opened = markers(image)
    xa, ya = cal["xa"], cal["ya"]
    my = max(ya.residual_px, 0.5)
    out = []
    for col, row, rad in (filled if kind == "filled" else opened):
        tol = 0.25 * rad + my
        y = ya.to_value(row)
        a, b = ya.to_value(row - tol), ya.to_value(row + tol)
        out.append({"x": float(xa.to_value(col)), "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
                    "px": [col, row], "px_lo": row - tol, "px_hi": row + tol,
                    "note": f"{kind} marker, radius {rad:.0f} px; x ticks misfit {xa.residual_px:.1f} px, "
                            f"y ticks misfit {ya.residual_px:.1f} px"})
    return out
