"""Fig. 9b (p. 12): calibration and marker finding shared by the circle and square readings.

Ordinate: the longest vertical dark run in the left half; ticks leave it to the right, labelled 1.2,
0.8, 0.4 from the top (the fourth group, at the abscissa, is the axes' corner). Abscissa: the longest
horizontal run in the lower half; ticks stand up from it at 0 (the axes' corner, where the label 0
stands), 2, 4, 6, 8, 10 ms. Each axis is a least-squares line; misfit = largest tick residual (px).

Markers: interior half-size and stroke are measured on the clean open markers; circles and squares are
found by ring / square-outline template matching (_common.template_markers). A circle drawn under a
square shows only its lower half; it is found with a lower-half template just below a square and
given 4 px more centring error. The legend's markers are left out: each has a horizontal line of its
inset voltage diagram (a dark run of 70 px or more) within 600 px to its left and 100 rows of it;
no data marker has (tick marks, 40 px, are excluded by starting 60 px right of the ordinate).
"""
import numpy as np

_c = None


def common():
    global _c
    if _c is None:
        import importlib.util
        import os
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_common.py")
        s = importlib.util.spec_from_file_location("_common", p)
        _c = importlib.util.module_from_spec(s)
        s.loader.exec_module(_c)
    return _c


def calibrate(image):
    C = common()
    d = C.dark_mask(image)
    H, W = d.shape
    oc, or0, or1, ocl, ocr = C.vertical_axis(d, 0, W // 2)
    ar, ac0, ac1, art, arb = C.horizontal_axis(d, H // 2, H)
    yt = [t for t in C.ticks_vertical_axis(d, ocl, ocr, or0, or1, "right") if t < art - 20]
    if len(yt) != 3:
        raise ValueError("expected 3 y ticks, found %r" % yt)
    ay, by, misy, _ = C.fit_axis(sorted(yt), [1.2, 0.8, 0.4])
    xt = C.ticks_horizontal_axis(d, art, arb, ac0, ac1, "up")
    if len(xt) != 6:
        raise ValueError("expected 6 x ticks, found %r" % xt)
    ax, bx, misx, _ = C.fit_axis(xt, [0, 2, 4, 6, 8, 10])
    return {"dark": d, "fx": lambda c: ax * c + bx, "fy": lambda r: ay * r + by, "misfit_y": misy,
            "misfit_x": misx, "box": (ocr + 10, 0, W - 1, art - 10), "C": C}


def _legend(d, m, c_min):
    r, c = int(round(m["r"])), int(round(m["c"]))
    for rr in range(max(0, r - 100), min(d.shape[0], r + 100)):
        n, _ = C_longest(d[rr, max(c_min, c - 600):max(c_min, c - 60)])
        if n >= 70:
            return True
    return False


def C_longest(v):
    return common().longest_run(v)


def markers(image):
    cal = calibrate(image)
    C, d, box = cal["C"], cal["dark"], cal["box"]
    half, stroke = C.marker_size(d, box)
    c_min = int(box[0]) + 60
    sq = [m for m in C.template_markers(d, box, "square", half, stroke) if not _legend(d, m, c_min)]
    ci = [m for m in C.template_markers(d, box, "circle", half, stroke) if not _legend(d, m, c_min)]
    hid = C.occluded_markers(d, box, "circle", half, stroke, sq + ci, sq)
    return cal, sq, ci + hid


def points(cal, ms, what):
    C = cal["C"]
    out = []
    for m in ms:
        extra = 4.0 if m.get("occluded") else 0.0
        p = C.to_points(cal, [m], what + (" (lower half visible under a square)" if extra else ""), centre_px=3.0 + extra)
        out += p
    return sorted(out, key=lambda p: p["x"])
