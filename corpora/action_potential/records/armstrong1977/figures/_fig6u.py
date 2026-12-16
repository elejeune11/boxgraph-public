"""Fig. 6 upper (p. 8): calibration and markers shared by the I_Na (circles) and Q (squares) readings.

Ordinate: the longest vertical dark run in the left half; ticks leave it to the right; the five
uppermost are labelled 1.0, 0.8, 0.6, 0.4, 0.2 (a mark at the corner is not a labelled tick).
Abscissa: the longest horizontal run in the lower half; ticks stand up from it at -60, -30, 0, 30,
60 mV (the group at the ordinate is the unlabelled corner). Least-squares lines; misfit = largest
tick residual in px.

Markers: ring / square-outline template matching with the interior half-size and stroke measured on
the clean open markers (score above 0.74, and above the other shape's score at the same place; the
places where curves cross score below 0.70). Letters and legend keys are left out: a letter ("Q")
encloses a tall interior, a legend key has a letter-sized isolated component just to its right
("Q", "I_Na"); dashes of the dashed curve are lower than letters. The inset pulse diagram has no
outlines of marker size that pass the threshold. The square at the
second-lowest potential of the steep part (-55 mV) is drawn under a circle and shows only its upper
half: it is found with an upper-half template just above a circle, with 4 px more centring error.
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
    yt = sorted(C.merge_close(C.ticks_vertical_axis(d, ocl, ocr, 0, int(art) - 5, "right")))[:5]
    if len(yt) != 5:
        raise ValueError("expected 5 y ticks, found %r" % yt)
    ay, by, misy, _ = C.fit_axis(yt, [1.0, 0.8, 0.6, 0.4, 0.2])
    xt = [t for t in C.merge_close(C.ticks_horizontal_axis(d, art, arb, 0, W, "up")) if t > ocr + 40]
    if len(xt) != 5:
        raise ValueError("expected 5 x ticks, found %r" % xt)
    ax, bx, misx, _ = C.fit_axis(xt, [-60, -30, 0, 30, 60])
    return {"dark": d, "fx": lambda c: ax * c + bx, "fy": lambda r: ay * r + by, "misfit_y": misy,
            "misfit_x": misx, "box": (ocr + 10, 0, W - 1, art - 10), "C": C}


def markers(image):
    cal = calibrate(image)
    C, d, box = cal["C"], cal["dark"], cal["box"]
    half, stroke = C.marker_size(d, box)
    hs = C.holes(d, box)
    sq = C.template_markers(d, box, "square", half, stroke, thr=0.74, margin=0.02)
    ci = C.template_markers(d, box, "circle", half, stroke, thr=0.74, margin=0.02)
    sq = [m for m in sq if not C.letter_interior(m, hs, half)]
    ci = [m for m in ci if not C.letter_interior(m, hs, half)]
    from scipy import ndimage as ndi
    lab, _ = ndi.label(d)
    sq = [m for m in sq if not C.legend_key(d, m, half, sq + ci, lab)]
    ci = [m for m in ci if not C.legend_key(d, m, half, sq + ci, lab)]
    hid = C.occluded_markers(d, box, "square", half, stroke, sq + ci, ci, thr=0.65, visible="upper")
    return cal, sq + hid, ci


def points(cal, ms, what):
    C = cal["C"]
    out = []
    for m in ms:
        extra = 4.0 if m.get("occluded") else 0.0
        out += C.to_points(cal, [m], what + (" (upper half visible above a circle)" if extra else ""), centre_px=3.0 + extra)
    return sorted(out, key=lambda p: p["x"])
