"""Measured points (markers) of the parameter figures of Connor & Stevens (1971c), Figs. 1-5.

Calibration is that of the figure's line reading (see _cs.py: ticks found on the image and matched
to the printed labels, straight-line fit, largest misfit kept).

Markers, found on the image with the x axis band (and everything below it) removed:
- open markers (circles, squares; diamonds, whose hole is taller than wide, with their own
  ratio): enclosed paper regions (holes) about as wide as tall (height/width 0.7 to 1.4) and of a marker's size (diameter dmin..dmax px, set per figure from the hole sizes
  seen in it). Where an axis or a line crosses a marker its hole is split; holes that touch the
  y-axis band from either side and overlap in rows are merged. The centre is the centre of the
  hole's bounding box;
- filled markers (discs, squares): local maxima of the distance from paper inside the ink
  (a marker's core is much farther from paper than any line, axis or tick: core_min px). Two
  markers that touch give two maxima; the centre is the centroid of the ink within 85% of the
  maximum distance around each maximum.

Which markers belong to the reading is chosen by picks: approximate pixel positions (column, row)
of the markers meant, one per marker. Each pick takes the nearest candidate of the requested kind
within `reach` px, so the value is always the marker's own position on the image; a pick with no
candidate within reach gives no value.

Interval (95%): a quarter of the marker's radius (the centre of a round or square mark is found
to well within it) plus the y misfit. A marker much smaller than the figure's typical one (a hole split by an axis or
covered by a line, a disc cut by the removed x axis) has an uncertain centre: its interval is the
typical radius plus the y misfit.
"""
from __future__ import annotations

import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_cs", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cs.py"))
_cs = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_cs)


def _open(ink, cal, dmin, dmax, aspect=(0.7, 1.4)):
    holes = ndi.binary_fill_holes(ink) & ~ink
    lab, n = ndi.label(holes)
    boxes = []
    for sl in ndi.find_objects(lab):
        r0, r1, c0, c1 = sl[0].start, sl[0].stop - 1, sl[1].start, sl[1].stop - 1
        if (r1 - r0 + 1) * (c1 - c0 + 1) > 4 * dmax * dmax:
            continue
        boxes.append([r0, r1, c0, c1])
    a0, a1 = cal["yband"]
    merged, used = [], set()
    for i, b in enumerate(boxes):  # holes split by the y axis: one each side, overlapping rows
        if i in used:
            continue
        for j, o in enumerate(boxes):
            if j <= i or j in used:
                continue
            left, right = (b, o) if b[2] < o[2] else (o, b)
            if (abs(left[3] - (a0 - 1)) <= 3 and abs(right[2] - (a1 + 1)) <= 3
                    and min(b[1], o[1]) >= max(b[0], o[0])):
                b = [min(b[0], o[0]), max(b[1], o[1]), min(b[2], o[2]), max(b[3], o[3])]
                used.add(j)
        merged.append(b)
    out = []
    for r0, r1, c0, c1 in merged:
        h, w = r1 - r0 + 1, c1 - c0 + 1
        d = max(h, w)
        if not (dmin <= d <= dmax) or not (aspect[0] <= h / w <= aspect[1]):
            continue
        out.append(((c0 + c1) / 2 + 0.5, (r0 + r1) / 2 + 0.5, d / 2.0))
    return out


def _filled(ink, core_min):
    edt = ndi.distance_transform_edt(ink)
    peak = (edt == ndi.maximum_filter(edt, size=int(2 * core_min) + 1)) & (edt >= core_min)
    lab, n = ndi.label(peak)
    out = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        r, c = int(rr[0]), int(cc[0])
        m = edt[r, c]
        k = int(np.ceil(m)) + 2
        sub = edt[max(0, r - k):r + k + 1, max(0, c - k):c + k + 1]
        yy, xx = np.nonzero(sub >= 0.85 * m)
        out.append((float(xx.mean() + max(0, c - k)) + 0.5, float(yy.mean() + max(0, r - k)) + 0.5, float(m)))
    # one marker can have a flat top with several maxima: keep one per marker
    keep = []
    for p in sorted(out, key=lambda q: -q[2]):
        if all(np.hypot(p[0] - q[0], p[1] - q[1]) > q[2] for q in keep):
            keep.append(p)
    return keep


def read_marks(image, calib, kind, picks, dmin=18, dmax=40, core_min=21, reach=30, cal=None, ylog=False,
               aspect=(0.7, 1.4), typical=None):
    """calib: (x labels, y labels, keyword arguments of _cs.calibrate); or pass a ready `cal`.
    ylog: the y axis was calibrated in log10 units; values are returned as 10**."""
    if cal is None:
        cal = _cs.calibrate(image, *calib[:2], **calib[2])
    ink = cal["ink"].copy()
    ink[cal["xband"][0] - 3:, :] = False
    cands = _open(ink, cal, dmin, dmax, aspect) if kind == "open" else _filled(ink, core_min)
    if typical is None:  # the caller may give the full marker radius, where lines also give candidates
        typical = float(np.median([c[2] for c in cands])) if cands else 0.0
    xa, ya = cal["xa"], cal["ya"]
    my = max(ya.residual_px, 0.5)
    out = []
    for pc, pr in picks:
        near = [c for c in cands if np.hypot(c[0] - pc, c[1] - pr) <= reach]
        if not near:
            out.append({"x": float(xa.to_value(pc)), "y": None,
                        "note": f"no {kind} marker found within {reach} px of the pick ({pc}, {pr})"})
            continue
        col, row, rad = min(near, key=lambda c: np.hypot(c[0] - pc, c[1] - pr))
        partial = rad < 0.8 * typical
        tol = (typical if partial else 0.25 * rad) + my
        y = ya.to_value(row)
        a, b = ya.to_value(row - tol), ya.to_value(row + tol)
        if ylog:
            y, a, b = 10.0 ** y, 10.0 ** a, 10.0 ** b
        note = (f"{kind} marker, radius {rad:.0f} px; x ticks misfit {xa.residual_px:.1f} px, "
                f"y ticks misfit {ya.residual_px:.1f} px")
        if partial:
            note += ("; marker smaller than the figure's typical one (split or covered by an axis or a line, "
                     "or cut by the removed x axis): centre uncertain to a marker radius")
        out.append({"x": float(xa.to_value(col)), "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
                    "px": [float(col), float(row)], "px_lo": row - tol, "px_hi": row + tol, "note": note})
    return sorted(out, key=lambda r: r["x"])
