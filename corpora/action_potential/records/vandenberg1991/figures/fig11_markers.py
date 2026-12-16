"""Fig. 11 (p. 16): the filled markers (Keynes 1986 triangles, Bezanilla & Armstrong 1977 circles).

Which marker set is returned is chosen by the module that loads this one (fig11_keynes.py,
fig11_ba.py). The curve and frame are removed by a morphological opening wider than the line;
the two legend markers (upper left, beside the legend text) are left out.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("fig11_common", os.path.join(os.path.dirname(__file__), "fig11_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)


def blobs(image):
    cal = _c.calibrate(image)
    m = cal["m"].copy()
    left, right, top, bottom = cal["box"]
    m[:, : left + 20] = False
    m[:, right - 20:] = False
    m[: top + 20, :] = False
    m[bottom - 20:, :] = False
    yy, xx = np.mgrid[-20:21, -20:21]
    disk = (xx ** 2 + yy ** 2) <= 20 ** 2  # 41 px across: wider than the 16-22 px line
    opened = ndimage.binary_opening(m, structure=disk)
    lab, n = ndimage.label(opened)
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        r0, r1 = sl[0].start, sl[0].stop
        c0, c1 = sl[1].start, sl[1].stop
        h, w = r1 - r0, c1 - c0
        if w < 60:
            continue
        blob = lab[sl] == k
        # shape: a triangle (apex up) is narrow near its top and wide near its bottom; a circle is not
        wt = blob[int(0.25 * h)].sum()
        wb = blob[int(0.75 * h)].sum()
        out.append({"r0": r0, "r1": r1, "c0": c0, "c1": c1, "h": h, "w": w, "taper": wt / max(wb, 1)})
    return cal, out


def _pt(cal, col, row, half_px, note, kind):
    x = float(np.polyval(cal["px"], col))
    y = _c.y_of(cal, row)
    dy = abs(_c.y_of(cal, row + half_px) - y) + cal["y_mis"]
    return {"x": x, "y": y, "lo": y - dy, "hi": y + dy, "px": [col, row], "note": note, "kind": kind}


def read_kind(image, kind):
    cal, bs = blobs(image)
    # the legend: blobs at the far left above y = 9.5 ms, beside the legend text
    x_of = lambda c: float(np.polyval(cal["px"], c))  # noqa: E731
    data = [b for b in bs if not (x_of((b["c0"] + b["c1"]) / 2) < -140 and _c.y_of(cal, b["r0"]) > 9.5)]
    singles = [b for b in data if b["h"] < 1.3 * b["w"]]
    tri = [b for b in singles if b["taper"] < 0.7]
    cir = [b for b in singles if b["taper"] >= 0.7]
    h_t = float(np.median([b["h"] for b in tri])) if tri else None
    d_c = float(np.median([b["w"] for b in cir])) if cir else None
    pts = []
    for b in tri:
        # a triangle marker's data point is the centre of its bounding box
        pts.append(_pt(cal, (b["c0"] + b["c1"]) / 2, (b["r0"] + b["r1"]) / 2, b["h"] * 0.2,
                       "isolated triangle, bounding-box centre; interval 20% of the marker height "
                       "(covers the centroid, h/6 below the box centre)", "triangle"))
    for b in cir:
        pts.append(_pt(cal, (b["c0"] + b["c1"]) / 2, (b["r0"] + b["r1"]) / 2, b["h"] * 0.1,
                       "isolated circle; interval 10% of the marker height", "circle"))
    for b in data:
        if b in singles:
            continue
        # a circle on top of a triangle: the circle fills the top, the triangle ends at the bottom
        col = (b["c0"] + b["c1"]) / 2
        dc = d_c or b["w"]
        ht = h_t or b["w"] * 0.9
        pts.append(_pt(cal, col, b["r0"] + dc / 2, dc * 0.25,
                       "circle overlapping a triangle: centre half a circle diameter below the blob top; wide interval", "circle"))
        pts.append(_pt(cal, col, b["r1"] - ht / 2, ht * 0.3,
                       "triangle under a circle: centre half a triangle height above the blob bottom; wide interval", "triangle"))
    pts = [p for p in pts if p["kind"] == kind]
    for p in pts:
        p.pop("kind")
    return sorted(pts, key=lambda p: p["x"])
