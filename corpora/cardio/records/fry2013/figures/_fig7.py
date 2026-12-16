"""Fig. 7 (p. 11): markers of the three cases in each panel.

Marker types, as in the caption: filled circle (variable HD, with metabolic regulation),
open circle (constant HD, with regulation), filled down-triangle (constant HD, no regulation).

Found in the image:
- solid markers: the dark mask opened with a disc of half the marker radius (lines vanish);
  each remaining blob is classed by how much of its bounding box it fills (a disc fills about
  0.79, a triangle about 0.5). A blob much larger than one marker is two touching markers and
  is not read.
- open circles: enclosed white regions (holes of the dark mask) of about the size of the
  open circle's interior and round; the open circles are drawn with a white fill, so their
  interior stays white even where they lie on another marker.
The marker radius is measured from the image (median half-height of the solid blobs).
A marker is taken at x when its centre lies within a third of a radius of x's column.
Interval: a quarter of the marker radius (where its centre is) plus the calibration misfit,
plus, for a triangle, the offset between its bounding-box centre and its centroid.
"""

import os
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _common as C  # noqa: E402

XL = [0, 2, 4, 6, 8, 10]


def _disc(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return xx ** 2 + yy ** 2 <= r * r


def find_markers(image, ylabels):
    cal = C.calibrate(image, XL, ylabels)
    d = cal["d"]
    m = 2
    inside = np.zeros_like(d)
    t, b = int(cal["top"]) - 40, int(cal["bottom"]) + 40
    lft, rgt = int(cal["left"]) - 40, int(cal["right"]) - m - int(cal["width"])
    inside[max(t, 0):b, max(lft, 0):rgt] = True
    # remove the frame lines themselves from the mask
    dd = d.copy()
    w = int(np.ceil(cal["width"])) + 2
    for v in (cal["top"], cal["bottom"]):
        dd[int(v) - w:int(v) + w + 1, :] = False
    for v in (cal["left"], cal["right"]):
        dd[:, int(v) - w:int(v) + w + 1] = False
    dd &= inside
    # solid blobs
    solid = ndimage.binary_opening(dd, structure=_disc(9))
    lab, n = ndimage.label(solid)
    blobs = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        if len(rr) < 300:
            continue
        h = rr.max() - rr.min() + 1
        wd = cc.max() - cc.min() + 1
        blobs.append({"rows": rr, "cols": cc, "h": h, "w": wd, "area": len(rr),
                      "fill": len(rr) / float(h * wd)})
    # marker radius: from the widest single solid blobs (a disc's diameter; a down-triangle's
    # top edge is about as wide as a disc), ignoring merged pairs
    sizes = sorted(bl["w"] for bl in blobs)
    single = [s for s in sizes if s <= 1.4 * sizes[0]] if sizes else []
    R = 0.5 * float(max(single)) if single else 25.0
    markers = []
    for bl in blobs:
        rr, cc = bl["rows"], bl["cols"]
        if max(bl["h"], bl["w"]) > 2.6 * R:
            markers.append({"kind": "merged", "col": cc.mean(), "row": rr.mean(),
                            "c0": cc.min(), "c1": cc.max(), "r0": rr.min(), "r1": rr.max()})
            continue
        bc = 0.5 * (cc.min() + cc.max())
        br = 0.5 * (rr.min() + rr.max())
        # a down-triangle is wide near its top and narrow near its bottom; a disc is symmetric
        r_up = rr.min() + int(0.25 * bl["h"])
        r_dn = rr.min() + int(0.75 * bl["h"])
        w_up = max(int((rr == r_up).sum()), 1)
        w_dn = max(int((rr == r_dn).sum()), 1)
        taper = w_up / float(w_dn)
        if 0.8 <= taper <= 1.25 and bl["fill"] > 0.68:
            markers.append({"kind": "filled", "col": cc.mean(), "row": rr.mean(), "extra": 0.0})
        elif taper > 1.8:
            # SigmaPlot centres a symbol on its bounding box; the centroid is a third of the way
            # from the base: the difference goes into the interval
            markers.append({"kind": "triangle", "col": bc, "row": br, "extra": abs(br - rr.mean())})
        else:
            markers.append({"kind": "unclear", "col": cc.mean(), "row": rr.mean(),
                            "c0": cc.min(), "c1": cc.max(), "r0": rr.min(), "r1": rr.max()})
    # open circles: round enclosed white regions of the interior size
    holes = ndimage.binary_fill_holes(dd) & ~dd
    lab, n = ndimage.label(holes)
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        h = rr.max() - rr.min() + 1
        wd = cc.max() - cc.min() + 1
        if not (1.5 * R <= h <= 2.1 * R and 1.5 * R <= wd <= 2.1 * R):  # letters' holes are smaller
            continue
        if abs(h - wd) > 0.25 * max(h, wd):
            continue
        if len(rr) / float(h * wd) < 0.65:
            continue
        markers.append({"kind": "open", "col": 0.5 * (cc.min() + cc.max()),
                        "row": 0.5 * (rr.min() + rr.max()), "extra": 0.0, "size": (int(h), int(wd))})
    return cal, R, markers


def read_series(image, at, kind, ylabels):
    cal, R, markers = find_markers(image, ylabels)
    out = []
    for x in at:
        col = C.col_of(cal, x)
        here = [mk for mk in markers if abs(mk["col"] - col) <= R / 3.0 and mk["kind"] == kind]
        if len(here) != 1:
            near = [mk["kind"] for mk in markers if abs(mk["col"] - col) <= 1.5 * R]
            note = (f"{len(here)} {kind} markers at this x; markers near: {near}" if here
                    else f"no {kind} marker found at this x (hidden under or merged with another"
                         f" marker); markers near: {near}")
            out.append({"x": x, "y": None, "note": note})
            continue
        mk = here[0]
        row = mk["row"]
        epx = 0.25 * R + cal["ymis"] + mk["extra"]
        y = C.val_y(cal, row)
        lo, hi = sorted([C.val_y(cal, row + epx), C.val_y(cal, row - epx)])
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(mk["col"]), float(row)], "px_lo": float(row - epx), "px_hi": float(row + epx),
                    "note": f"{kind} marker, radius {R:.0f} px, centre column {mk['col']:.0f}"
                            f" (x {cal['xa'] + cal['xb'] * mk['col']:.3f})"})
    return out
