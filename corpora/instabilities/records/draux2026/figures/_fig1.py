"""Fig. 1(e) and 1(f) (PDF p. 2): measured points, all log10 axes.

Calibration (see _draux.py).
(e) x: the four long ticks on the bottom frame are 10^-1, 10^0, 10^1, 10^2 and the left frame
10^-2; y: the two long ticks on the left frame are 10^1 and 10^0 (top to bottom) and the bottom
frame 10^-1.
(f) x: the two long ticks on the bottom frame are 0.1 and 1, and the short ticks between them
and left of 0.1 are the minor ticks 0.04 ... 0.09 and 0.2 ... 0.9, matched in order; y: the long
ticks on the left frame are 2, 1, 0.5 (top to bottom), the short ticks below 1 are 0.9 ... 0.6
and 0.4, 0.3, and the bottom frame is 0.2.

Markers. (e): the filled blue discs (circular indented) and the blue discs with a light centre
(circular impacted) are blobs of the blue fill (within 60 in RGB of rgb(40, 120, 184)), holes
filled, opened by a 6 px disc; a blob whose centre pixel is light is "impacted". The green
crosses (rectangular compressed) are blobs of the light green (within 60 of rgb(120, 200, 120));
the centre of a cross is the centre of its bounding box. (f): discs of each legend colour
(within 60 of the colour), holes filled and opened by a 12 px disc, which removes the thin
coloured arrows and the lambda_0 labels; blobs smaller than a third of a whole disc (arrow
heads) are left out, and so is any blob not ringed by the markers' dark outline (at least a
quarter of the 12 px band around it dark): the arrows and labels have no outline.
The legend's sample markers lie in a block the data never reach (e: mu V < 0.1 N/m with
lambda_0 < 0.6 mm; f: t > 0.15 s with lambda < 0.5 mm) and are left out there.
A disc partly hidden under a neighbour has its centroid pulled away from the hidden part, so
the interval of each point is the marker's full radius minus the radius of the largest disc
inside the visible part (from the distance transform), plus 4 px, plus twice the axis rms.
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi


def _shared():
    spec = importlib.util.spec_from_file_location("draux2026_shared", Path(__file__).with_name("_draux.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


BLUE_E = (40, 120, 184)
GREEN_E = (120, 200, 120)
F_COLOURS = {200: (232, 56, 40), 100: (216, 184, 8), 50: (72, 168, 88), 20: (72, 152, 200)}


def _cal_e(D, dk, fr):
    top, bottom, left, right = fr
    xm = D.majors(D.ticks(dk, fr, "bottom"), 40)
    ym = D.majors(D.ticks(dk, fr, "left"), 40)
    if len(xm) != 4 or len(ym) != 2:
        raise RuntimeError(f"Fig. 1(e): expected 4 x and 2 y majors, found {xm} {ym}")
    xa = D.Axis([left] + xm, [0.01, 0.1, 1.0, 10.0, 100.0], True)
    ya = D.Axis(ym + [bottom], [10.0, 1.0, 0.1], True)
    return xa, ya


def _cal_f(D, dk, fr):
    top, bottom, left, right = fr
    tb = D.ticks(dk, fr, "bottom")
    tl = D.ticks(dk, fr, "left")
    xmaj = [p for p, n in tb if n >= 40]
    if len(xmaj) != 2:
        raise RuntimeError(f"Fig. 1(f): expected 2 x majors, found {tb}")
    xmin_l = [p for p, n in tb if n < 40 and p < xmaj[0]]
    xmin_r = [p for p, n in tb if n < 40 and xmaj[0] < p < xmaj[1]]
    if len(xmin_l) != 6 or len(xmin_r) != 8:
        raise RuntimeError(f"Fig. 1(f): expected 6 and 8 x minors, found {xmin_l} {xmin_r}")
    xpx = xmin_l + [xmaj[0]] + xmin_r + [xmaj[1]]
    xv = [0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1] + [0.1 * k for k in range(2, 10)] + [1.0]
    ymaj = [p for p, n in tl if n >= 40]
    if len(ymaj) != 3:
        raise RuntimeError(f"Fig. 1(f): expected 3 y majors, found {tl}")
    ymin_a = [p for p, n in tl if n < 40 and ymaj[1] < p < ymaj[2]]
    ymin_b = [p for p, n in tl if n < 40 and p > ymaj[2]]
    if len(ymin_a) != 4 or len(ymin_b) != 2:
        raise RuntimeError(f"Fig. 1(f): expected 4 and 2 y minors, found {ymin_a} {ymin_b}")
    ypx = [ymaj[0], ymaj[1]] + ymin_a + [ymaj[2]] + ymin_b + [bottom]
    yv = [2.0, 1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2]
    return D.Axis(xpx, xv, True), D.Axis(ypx, yv, True)


def _points(D, mask_open, xa, ya, keep, r_full=None, what="", dk=None):
    lab, n = ndi.label(mask_open)
    dist = ndi.distance_transform_edt(mask_open)
    objs = ndi.find_objects(lab)
    found = []
    H, W = mask_open.shape
    for i, sl in enumerate(objs):
        sub = lab[sl] == i + 1
        area = int(sub.sum())
        rr, cc = np.nonzero(sub)
        col, row = float(cc.mean() + sl[1].start), float(rr.mean() + sl[0].start)
        r_in = float(dist[sl][sub].max())
        if dk is not None:
            # markers carry a dark outline; arrows and labels drawn in the same colour do not
            r0, r1 = max(sl[0].start - 14, 0), min(sl[0].stop + 14, H)
            c0, c1 = max(sl[1].start - 14, 0), min(sl[1].stop + 14, W)
            blob = lab[r0:r1, c0:c1] == i + 1
            ring = ndi.binary_dilation(blob, iterations=12) & ~ndi.binary_dilation(blob, iterations=1)
            if dk[r0:r1, c0:c1][ring].mean() < 0.25:
                continue
        found.append((col, row, area, r_in, sl))
    if not found:
        return [], 0.0
    if r_full is None:
        big = sorted(f[3] for f in found)
        r_full = float(np.median(big[len(big) // 2:]))
    out = []
    for col, row, area, r_in, sl in found:
        if r_in < r_full / 3.0:
            continue  # arrow heads, letters
        x, y = xa.val(col), ya.val(row)
        if not keep(x, y, sl):
            continue
        d = max(r_full - r_in, 0.0) + 4.0
        dy = d + 2 * ya.rms_px
        dx = d + 2 * xa.rms_px
        lo, hi = sorted([ya.val(row + dy), ya.val(row - dy)])
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [col, row], "px_lo": row - dy, "px_hi": row + dy,
                    "note": f"{what}marker radius {r_full:.0f} px, visible {r_in:.0f} px; x +-{dx:.0f} px; "
                            f"axis rms x {xa.rms_px:.1f}, y {ya.rms_px:.1f} px"})
    out.sort(key=lambda r: r["x"])
    return out, r_full


def _open(mask, r):
    m = ndi.binary_fill_holes(mask)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return ndi.binary_opening(m, structure=(yy ** 2 + xx ** 2) <= r * r)


def read_e(image, at, which):
    D = _shared()
    dk = D.dark(image)
    fr = D.frame(dk)
    top, bottom, left, right = fr
    xa, ya = _cal_e(D, dk, fr)
    inside = np.zeros(dk.shape, bool)
    inside[top + 6:bottom - 6, left + 6:right - 6] = True

    def not_legend(x, y, sl):
        return not (x < 0.1 and y < 0.6)

    if which == "rect":
        m = D.colour_mask(image, GREEN_E, 60) & inside
        lab, n = ndi.label(ndi.binary_dilation(m, iterations=2))
        out = []
        sizes = [(s[1].stop - s[1].start) for s in ndi.find_objects(lab)]
        size = float(np.median([s for s in sizes if s > 20])) if sizes else 0.0
        for sl in ndi.find_objects(lab):
            w = sl[1].stop - sl[1].start
            h = sl[0].stop - sl[0].start
            if w < 0.6 * size or h < 0.6 * size:
                continue
            col = (sl[1].start + sl[1].stop - 1) / 2.0
            row = (sl[0].start + sl[0].stop - 1) / 2.0
            x, y = xa.val(col), ya.val(row)
            if not not_legend(x, y, sl):
                continue
            d = 0.5 * abs(w - h) + 4 + 2 * ya.rms_px
            lo, hi = sorted([ya.val(row + d), ya.val(row - d)])
            out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [col, row], "px_lo": row - d, "px_hi": row + d,
                        "note": f"cross {w}x{h} px, centre of its bounding box"})
        out.sort(key=lambda r: r["x"])
        return _dbg(out)
    m = _open(D.colour_mask(image, BLUE_E, 60) & inside, 6)
    light = image[..., :3].astype(float).mean(axis=2) > 170

    def keep(x, y, sl):
        if not not_legend(x, y, sl):
            return False
        r0, r1 = sl[0].start, sl[0].stop
        c0, c1 = sl[1].start, sl[1].stop
        rc, cc = (r0 + r1) // 2, (c0 + c1) // 2
        k = max(2, (r1 - r0) // 8)
        is_ring = light[rc - k:rc + k + 1, cc - k:cc + k + 1].mean() > 0.5
        return is_ring == (which == "impacted")

    out, _ = _points(D, m, xa, ya, keep, what=which + "; ", dk=D.dark(image, 90))
    return _dbg(out)


def read_f(image, at, V):
    D = _shared()
    dk = D.dark(image)
    fr = D.frame(dk)
    top, bottom, left, right = fr
    xa, ya = _cal_f(D, dk, fr)
    inside = np.zeros(dk.shape, bool)
    inside[top + 6:bottom - 6, left + 6:right - 6] = True
    m = _open(D.colour_mask(image, F_COLOURS[V], 60) & inside, 12)

    def keep(x, y, sl):
        return not (x > 0.15 and y < 0.5)

    out, _ = _points(D, m, xa, ya, keep, dk=D.dark(image, 90))
    return _dbg(out)


def _dbg(out):
    D = _shared()
    if D.DEBUG:
        raise RuntimeError("DEBUG n=%d " % len(out) + "; ".join(
            f"{r['x']:.3g},{r['y']:.3g} [{r['lo']:.3g},{r['hi']:.3g}] px {r['px'][0]:.0f},{r['px'][1]:.0f}"
            for r in out))
    return out
