"""Fig. 3 (p. 6): calibration shared by the square and circle readings.

Ordinate: the longest vertical dark run in the left half; its ticks leave it to the right, labelled
1.0 (upper) and 0.5; the label 0 stands at the abscissa, so the abscissa's row is y = 0. Abscissa:
the longest horizontal run in the lower half; its ticks stand up from it, labelled 1 ... 10 ms (the
first group at the ordinate itself is the axes' corner and is not used). Both axes are fitted by least
squares; the misfit is the largest tick residual in px.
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
    if len(yt) != 2:
        raise ValueError("expected 2 y ticks (1.0, 0.5), found %r" % yt)
    ay, by, misy, _ = C.fit_axis(sorted(yt) + [ar], [1.0, 0.5, 0.0])
    xt = [t for t in C.ticks_horizontal_axis(d, art, arb, ac0, ac1, "up") if t > ocr + 20]
    if len(xt) != 10:
        raise ValueError("expected 10 x ticks (1..10 ms), found %r" % xt)
    ax, bx, misx, _ = C.fit_axis(xt, list(range(1, 11)))
    return {"dark": d, "fx": lambda c: ax * c + bx, "fy": lambda r: ay * r + by, "misfit_y": misy,
            "misfit_x": misx, "box": (ocr + 8, 0, W, art - 8), "C": C}


def markers(image, want):
    cal = calibrate(image)
    C = cal["C"]
    hs = C.holes(cal["dark"], cal["box"])
    sel = [h for h in hs if C.hole_kind_t(h, 0.82) == want]
    return cal, sel
