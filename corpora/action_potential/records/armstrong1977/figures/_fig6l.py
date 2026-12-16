"""Fig. 6 lower (p. 8): calibration and markers shared by the I_Na (open) and Q (filled) readings.

Two ordinates: the left one (the longest vertical run in the left half) for I_Na, labelled 1.0, 0.75,
0.50, 0.23 from the top; the right one (the longest vertical run in the right half) for Q, labelled
1.0, 0.75, 0.50, 0.35. Their ticks point into the plot; the first and last groups on each are the
corners of the frame and the two marks just above the left corner are the axis-break sign, so the
four ticks used on each side are the 2nd to 5th groups from the top. The left axis is not exactly
linear between 0.50 and 0.23 (a broken axis, drawn by hand); its misfit is carried into the
intervals. Abscissa: the longest horizontal run in the lower half; ticks stand up from it at 0 (the
corner, where the label 0 stands), 5, 10, 15 ms (the last group is the frame's right corner).

Markers: open circles by ring template matching (score above 0.74, interior size and stroke measured
on clean circles); an open circle drawn under a filled one shows only its lower half and is found
with a lower-half template below a filled dot (4 px more centring error). Filled dots: an opening of
the dark mask with a disc of radius 16 px; the two touching dots at the shortest intervals come out
as one wide blob and are split in two along x. Legend keys (a letter-sized isolated component just
to their right: "Q", "I_Na") are left out.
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
    rc, rr0, rr1, rcl, rcr = C.vertical_axis(d, W // 2, W)
    ar, ac0, ac1, art, arb = C.horizontal_axis(d, H // 2, H)
    yl = sorted(C.merge_close(C.ticks_vertical_axis(d, ocl, ocr, 0, H, "right")))[1:5]
    yr = sorted(C.merge_close(C.ticks_vertical_axis(d, rcl, rcr, 0, H, "left")))[1:5]
    if len(yl) != 4 or len(yr) != 4:
        raise ValueError("expected 4 + 4 y ticks, found %r %r" % (yl, yr))
    al, bl, misl, _ = C.fit_axis(yl, [1.0, 0.75, 0.50, 0.23])
    aR, bR, misR, _ = C.fit_axis(yr, [1.0, 0.75, 0.50, 0.35])
    xt = sorted(C.merge_close(C.ticks_horizontal_axis(d, art, arb, 0, W, "up")))[:4]
    if len(xt) != 4:
        raise ValueError("expected 4 x ticks, found %r" % xt)
    ax, bx, misx, _ = C.fit_axis(xt, [0, 5, 10, 15])
    box = (ocr + 10, 40, rcl - 10, art - 10)
    left = {"fx": lambda c: ax * c + bx, "fy": lambda r: al * r + bl, "misfit_y": misl, "misfit_x": misx}
    right = {"fx": lambda c: ax * c + bx, "fy": lambda r: aR * r + bR, "misfit_y": misR, "misfit_x": misx}
    return {"dark": d, "box": box, "left": left, "right": right, "C": C}


def markers(image):
    cal = calibrate(image)
    C, d, box = cal["C"], cal["dark"], cal["box"]
    half, stroke = C.marker_size(d, box)
    fil = C.split_wide(C.filled_markers(d, 16, box, 1500, 9000))
    ope = C.template_markers(d, box, "circle", half, stroke, thr=0.74, others=("circle", "square"))
    from scipy import ndimage as ndi
    lab, _ = ndi.label(d)
    allm = fil + ope
    fil = [m for m in fil if not C.legend_key(d, m, half, allm, lab)]
    ope = [m for m in ope if not C.legend_key(d, m, half, allm, lab)]
    hid = C.occluded_markers(d, box, "circle", half, stroke, fil + ope, fil, thr=0.7, visible="lower")
    return cal, ope + hid, fil


def points(cal, axis, ms, what):
    C = cal["C"]
    a = cal[axis]
    out = []
    for m in ms:
        extra = 4.0 if m.get("occluded") else (6.0 if m.get("split") else 0.0)
        tag = " (lower half visible under a filled dot)" if m.get("occluded") else (
            " (one of two touching dots split along x)" if m.get("split") else "")
        out += C.to_points(a, [m], what + tag, centre_px=3.0 + extra)
    return sorted(out, key=lambda p: p["x"])
