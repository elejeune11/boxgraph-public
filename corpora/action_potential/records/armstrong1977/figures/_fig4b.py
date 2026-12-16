"""Fig. 4b (p. 7): calibration and markers shared by the triangle (-I_Na) and square (OFF:ON excess)
readings. A semilog plot with two logarithmic ordinates.

Left ordinate (-I_Na, uA/cm^2): the longest vertical run in the left half; its ticks point into the
plot; the first group is the frame's top corner, the next six are labelled 150, 100, 80, 40, 30, 20.
Right ordinate (OFF/ON - OFF/ON at infinity): the longest vertical run in the right half; ticks point
left; the first group is the frame's top corner, the next four are labelled 0.69, 0.50, 0.25, 0.10
(the last is the foot of the axis). Each ordinate is fitted as log10(value) = a*row + b by least
squares over all its labelled ticks. Neither set of ticks lies on one log scale: on the left, 150,
100, 30 and 20 agree within a few px but 80 and 40 are about 115 and 60 px off; on the right the
four ticks scatter by up to about 40 px. The misfit (largest tick residual) goes into every interval,
so it is large here. Abscissa: the longest horizontal run in the lower half; ticks stand up at 2, 4,
6 ms (the first group is the unlabelled corner).

Markers: square-outline and triangle-outline template matching (interior sizes measured on the clean
markers; a marker counts as a square or triangle where that template scores above 0.6 and above the
other). A triangle is read at the centre of its bounding box; its centroid lies one sixth of its
height lower, so 8 px are added to its centring error.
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
    yl = sorted(C.merge_close(C.ticks_vertical_axis(d, ocl, ocr, 0, int(art) - 5, "right")))[1:7]
    yr = sorted(C.merge_close(C.ticks_vertical_axis(d, rcl, rcr, 0, H, "left")))[1:5]
    if len(yl) != 6 or len(yr) != 4:
        raise ValueError("expected 6 + 4 y ticks, found %r %r" % (yl, yr))
    al, bl, misl, resl = C.fit_axis(yl, [150, 100, 80, 40, 30, 20], log=True)
    aR, bR, misR, resR = C.fit_axis(yr, [0.69, 0.50, 0.25, 0.10], log=True)
    xt = [t for t in C.merge_close(C.ticks_horizontal_axis(d, art, arb, 0, W, "up")) if t > ocr + 40]
    if len(xt) != 3:
        raise ValueError("expected 3 x ticks, found %r" % xt)
    ax, bx, misx, _ = C.fit_axis(xt, [2, 4, 6])
    box = (ocr + 30, 60, rcl - 10, art - 10)  # a marker centre is at least a marker half-size from the axis
    left = {"fx": lambda c: ax * c + bx, "fy": lambda r: 10 ** (al * r + bl), "misfit_y": misl, "misfit_x": misx,
            "res": resl}
    right = {"fx": lambda c: ax * c + bx, "fy": lambda r: 10 ** (aR * r + bR), "misfit_y": misR, "misfit_x": misx,
             "res": resR}
    return {"dark": d, "box": box, "left": left, "right": right, "C": C}


def markers(image):
    cal = calibrate(image)
    C, d, box = cal["C"], cal["dark"], cal["box"]
    half, stroke = C.marker_size(d, box)
    C.TRI["hw"], C.TRI["hh"] = C.triangle_size(d, box)
    sq = C.template_markers(d, box, "square", half, stroke, thr=0.6, others=("square", "triangle"))
    tr = C.template_markers(d, box, "triangle", half, stroke, thr=0.6, others=("square", "triangle"))
    return cal, sq, tr


def points(cal, axis, ms, what, extra):
    C = cal["C"]
    return sorted(C.to_points(cal[axis], ms, what, centre_px=3.0 + extra), key=lambda p: p["x"])
