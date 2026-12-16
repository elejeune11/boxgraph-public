"""Fig. 8 (p. 11): calibration and markers shared by the slow (filled) and fast (open) readings.

Ordinate: the longest vertical dark run in the left half (searched over its full height, the line
has scan breaks); ticks leave it to the right; the five uppermost, labelled 1000, 800, 600, 400,
200 e/um^2, are used (marks lower down, near the corner, are ink specks, not labelled ticks).
Abscissa: the longest horizontal run in the lower half; ticks at least 20 px tall stand up from it,
labelled 5, 10, 15 ms (the group at the ordinate, the unlabelled corner, is not used). Least-squares
lines; misfit = largest tick residual in px.

Filled circles (slow component): what survives an opening of the dark mask with a disc of radius 16 px
(lines, rings and letters are thinner), with an area of a marker. Open circles (fast component):
ring template matching with the interior half-size and stroke measured on clean open circles; the two
overlapping open circles at 10 ms are separate peaks.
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
    yt = sorted(C.merge_close(C.ticks_vertical_axis(d, ocl, ocr, 0, int(art) - 5, "right", lo=20)))[:5]
    if len(yt) != 5:
        raise ValueError("expected 5 y ticks, found %r" % yt)
    ay, by, misy, _ = C.fit_axis(yt, [1000, 800, 600, 400, 200])
    xt = [t for t in C.merge_close(C.ticks_horizontal_axis(d, art, arb, 0, W, "up", lo=20)) if t > ocr + 40]
    if len(xt) != 3:
        raise ValueError("expected 3 x ticks, found %r" % xt)
    ax, bx, misx, _ = C.fit_axis(xt, [5, 10, 15])
    return {"dark": d, "fx": lambda c: ax * c + bx, "fy": lambda r: ay * r + by, "misfit_y": misy,
            "misfit_x": misx, "box": (ocr + 10, 0, W - 1, art - 10), "C": C}


def filled(image):
    cal = calibrate(image)
    C = cal["C"]
    return cal, C.filled_markers(cal["dark"], 16, cal["box"], 1500, 5000)


def open_circles(image):
    cal = calibrate(image)
    C, d, box = cal["C"], cal["dark"], cal["box"]
    half, stroke = C.marker_size(d, box)
    return cal, C.template_markers(d, box, "circle", half, stroke, others=("circle", "square"))
