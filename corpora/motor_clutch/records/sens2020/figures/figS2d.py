"""Shared reading code for the three panels of Fig. S2(d) (p. 14), not a reading itself.

Each panel plots computed periods as blue dots joined by a blue line. The axes are calibrated from
their major ticks (about 20 px; minor ticks 11-12 px) and the printed labels, with the axis crossing
added as the 0 mark (the tick spacing puts 0 there to within 1 px on every axis).
Dots: the blue mask is eroded by a disc a little wider than the joining line, which removes the
line and leaves the dot cores; each core's centroid is a point. Cores much larger than the
typical one are dots that overlap (they crowd near the ends of the curves) and are not read.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("sens2020_axes", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)


def blue_colour(image):
    a = image[..., :3].reshape(-1, 3).astype(int)
    sel = a[(a[:, 2] > a[:, 0] + 50) & (a[:, 2] > 120)]
    vals, counts = np.unique(sel, axis=0, return_counts=True)
    return tuple(int(v) for v in vals[np.argmax(counts)])


def line_halfwidth(mask):
    """Half the commonest vertical run length of the mask: the joining line's half-thickness."""
    hs = []
    for c in range(0, mask.shape[1], 5):
        for _, h in S.column_runs(mask, c, 0, mask.shape[0]):
            hs.append(int(round(2 * h)))
    vals, counts = np.unique(hs, return_counts=True)
    return float(vals[np.argmax(counts)]) / 2.0


def read_markers(image, xcal, ycal, note="", x_origin=True):
    from scipy import ndimage
    # ticks stand above the x axis (side 1) and right of the y axis (side 2); the strokes on the
    # other sides are the axis lines running past the crossing
    xextra = [("other_axis", 0.0)] if x_origin else []
    xax, xl, _ = S.calibrate(image, "x", xcal[0], xcal[1], major=(18, 24), side=1, extra=xextra)
    yax, yl, _ = S.calibrate(image, "y", ycal[0], ycal[1], major=(18, 24), side=2, extra=[("other_axis", 0.0)])
    m = S.color_mask(image, blue_colour(image), tol=40.0)
    hw = line_halfwidth(m)
    rad = int(round(2.2 * hw)) + 1
    yy, xx = np.mgrid[-rad:rad + 1, -rad:rad + 1]
    disc = (xx * xx + yy * yy) <= rad * rad
    core = ndimage.binary_erosion(m, structure=disc)
    bl = S.blobs(core, 5, 10 ** 7)
    areas = np.array([b[2] for b in bl], float)
    typical = float(np.median(areas))
    out = []
    for b in bl:
        if b[2] > 1.6 * typical:
            continue
        p = S.marker_point(xax, yax, b, (f"dot core after erosion by a disc of radius {rad} px "
                                        f"(line half-width {hw:.1f} px)" + (f"; {note}" if note else "")))
        out.append(p)
    return sorted(out, key=lambda q: q["x"])
