"""Fig. 8: the black dots: measured traction stress (data of [25]; the caption says identical to the
circular symbols of Fig. 5).

The dots are small filled black discs with no visible error bars. The axes are calibrated as for the
other figures (_li.calibrate: major ticks matched to the printed labels). The black mask inside the plot
box is split into connected pieces; the curve is the one piece far larger than the rest, and every other
piece is a dot, read at its centroid. A piece about twice the typical dot area is two touching dots: it is
split in two along its longer side (k-means on that coordinate) and each half read at its own centroid.
"""
import os
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _li  # noqa: E402

X_LABELS = [5, 10, 15, 20, 25, 30]
Y_LABELS = [10, 20, 30, 40, 50, 60, 70]


def _split(rr, cc):
    """Two touching dots: split along the longer extent by 2-means on that coordinate."""
    v = cc if (cc.max() - cc.min()) >= (rr.max() - rr.min()) else rr
    a, b = float(v.min()), float(v.max())
    for _ in range(50):
        lab = np.abs(v - a) <= np.abs(v - b)
        a2, b2 = float(v[lab].mean()), float(v[~lab].mean())
        if a2 == a and b2 == b:
            break
        a, b = a2, b2
    return [(rr[lab], cc[lab]), (rr[~lab], cc[~lab])]


def read(image, at):
    xa, ya, interior = _li.calibrate(image, X_LABELS, Y_LABELS)
    m = _li.colour_mask(image, "black")
    c0, r0, c1, r1 = interior
    keep = np.zeros_like(m)
    keep[int(r0):int(r1), int(c0):int(c1)] = m[int(r0):int(r1), int(c0):int(c1)]
    lab, n = ndimage.label(keep, structure=np.ones((3, 3)))
    pieces = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        rr, cc = np.nonzero(lab == k)
        pieces.append((rr, cc))
    areas = np.array([len(rr) for rr, _ in pieces])
    curve = int(np.argmax(areas))
    dots = [p for i, p in enumerate(pieces) if i != curve]
    typical = float(np.median([len(rr) for rr, _ in dots]))
    found = []
    for rr, cc in dots:
        if len(rr) < 0.5 * typical:
            continue  # a speck, not a dot
        if len(rr) > 1.6 * typical:
            for r2, c2 in _split(rr, cc):
                found.append((r2, c2, f"two touching dots (piece of {len(rr)} px, typical dot {typical:.0f} px) split in two"))
        else:
            found.append((rr, cc, f"dot centroid; area {len(rr)} px"))
    out = []
    for rr, cc, note in sorted(found, key=lambda f: f[1].mean()):
        cx, cy = float(cc.mean()), float(rr.mean())
        half = 3.0 + ya.misfit_px  # centroid of a symmetric disc: a few px, plus the calibration misfit
        if "split" in note:
            half += 4.0
        out.append({"x": xa.value(cx), "y": ya.value(cy), "lo": ya.value(cy + half), "hi": ya.value(cy - half),
                    "px": [cx, cy], "px_lo": cy - half, "px_hi": cy + half,
                    "note": note + "; no error bars drawn"})
    return out
