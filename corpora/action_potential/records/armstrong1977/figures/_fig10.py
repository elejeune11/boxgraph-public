"""Fig. 10a and 10b (p. 14): calibration and markers shared by the four readings (one helper for both
panels, which are drawn alike).

Left ordinate (ON, Q in e/um^2): the longest vertical run in the left half; its ticks cross it;
those leaving it to the right, from the top, are labelled 1500, 1000, 500 (a mark at the corner is
not a labelled tick). Right ordinate (A in panel a, I in panel b; e/um^2, a translated scale): the
longest vertical run in the right half; ticks leave it to the left, labelled 500, 0, -500, -1000 from
the top (the last group is the frame's corner). Abscissa (V_m, mV): the longest horizontal run in the
lower half; ticks stand up from it at -80, -40, 0, 40 (the first and last groups are the corners).
Least-squares lines; misfit = largest tick residual in px.

Markers: the outlines are bold, many pairs overlap (ON and A/I at the same V_m) and the curves pass
through most of them, so automatic detection confuses circles and squares here. Each data marker is
therefore given an approximate pixel position and kind, picked by eye on the rendered crop (SEEDS,
below; legend keys and inset diagrams are simply not seeded), and its centre is the position within
20 px (8 px where another marker overlaps) where its kind's template (square outline or ring, interior
size and stroke measured on the clean markers) scores highest. The values come from those positions
and the axis calibration only.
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
    yl = [t for t in sorted(C.merge_close(C.ticks_vertical_axis(d, ocl, ocr, 0, int(art) - 30, "right")))][:3]
    yr = [t for t in sorted(C.merge_close(C.ticks_vertical_axis(d, rcl, rcr, 0, int(art) - 30, "left")))][:4]
    if len(yl) != 3 or len(yr) != 4:
        raise ValueError("expected 3 + 4 y ticks, found %r %r" % (yl, yr))
    al, bl, misl, _ = C.fit_axis(yl, [1500, 1000, 500])
    aR, bR, misR, _ = C.fit_axis(yr, [500, 0, -500, -1000])
    xt = [t for t in C.merge_close(C.ticks_horizontal_axis(d, art, arb, 0, W, "up")) if ocr + 40 < t < rcl - 40]
    if len(xt) != 4:
        raise ValueError("expected 4 x ticks, found %r" % xt)
    ax, bx, misx, _ = C.fit_axis(xt, [-80, -40, 0, 40])
    box = (ocr + 30, 0, rcl - 30, art - 30)
    # inset diagrams: long horizontal lines inside the plot
    ins = []
    for r in range(0, int(art) - 40):
        n, s = C.longest_run(d[r, int(ocr) + 5:int(rcl) - 5])
        if n >= 300:
            ins.append((r, int(ocr) + 5 + s, int(ocr) + 5 + s + n))
    left = {"fx": lambda c: ax * c + bx, "fy": lambda r: al * r + bl, "misfit_y": misl, "misfit_x": misx}
    right = {"fx": lambda c: ax * c + bx, "fy": lambda r: aR * r + bR, "misfit_y": misR, "misfit_x": misx}
    return {"dark": d, "box": box, "left": left, "right": right, "inset": ins, "C": C}


# Approximate marker positions (crop pixels at 1200 dpi), picked by eye on the rendered crop to say
# WHICH marks are data and of which kind; each is refined below to the position where its kind's
# template scores highest within 20 px. They are positions on the image, not values from the paper.
SEEDS = {
    "a": {"square": [(656, 2148), (777, 2119), (880, 1925), (1096, 1639), (1195, 1515), (1307, 1287),
                     (1412, 1232), (1518, 884), (1617, 867), (1729, 750), (1822, 743)],
          "circle": [(561, 2264), (777, 2065), (886, 2012), (990, 1810), (1096, 1708), (1197, 1672),
                     (1302, 1330), (1410, 1072), (1512, 876), (1612, 760), (1727, 593), (1837, 516)]},
    "b": {"square": [(390, 2372), (500, 2255), (604, 2099), (712, 1943), (819, 1784), (923, 1469),
                     (1034, 1244), (1144, 1140), (1250, 852), (1356, 933), (1462, 712), (1560, 660),
                     (1669, 621), (1781, 614)],
          "circle": [(399, 1511), (500, 1294), (607, 1144), (718, 1082), (819, 995), (930, 914),
                     (1036, 806), (1138, 750), (1245, 696), (1352, 653), (1562, 634, 8), (1775, 709)]},
}


def markers(image, panel):
    cal = calibrate(image)
    C, d, box = cal["C"], cal["dark"], cal["box"]
    half, stroke = C.marker_size(d, box)
    out = {}
    for kind in ("square", "circle"):
        s = C.score_map(d, kind, half, stroke)
        ms = []
        for seed in SEEDS[panel][kind]:
            c, r = seed[0], seed[1]
            k = seed[2] if len(seed) > 2 else 20  # a smaller window where another marker overlaps
            w = s[r - k:r + k + 1, c - k:c + k + 1]
            i, j = np.unravel_index(int(np.argmax(w)), w.shape)
            ms.append({"c": float(c - k + j), "r": float(r - k + i), "score": float(w[i, j])})
        out[kind] = ms
    return cal, out["square"], out["circle"]


def points(cal, axis, ms, what):
    C = cal["C"]
    return sorted(C.to_points(cal[axis], ms, what), key=lambda p: p["x"])
