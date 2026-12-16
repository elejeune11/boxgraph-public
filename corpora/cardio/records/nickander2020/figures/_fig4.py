"""Fig. 4 (p. 5): scatter of MBV (y, %) against ECV (x, %), one black disc per volunteer and state
(rest and stress pooled), with a dotted regression line.

Calibration, from the image:
- ink is any pixel darker than mid-grey; the y axis is the leftmost run of columns whose ink covers
  at least 50% of the height, the x axis the lowest run of rows covering at least 50% of the width;
- the x ticks are the short vertical marks 3-12 px below the x axis, the y ticks the short horizontal
  marks 3-12 px left of the y axis; the 20 tick of x and the 5 tick of y coincide with the other
  axis' line, so when one mark is missing at that end the axis line is taken for it. The marks are
  matched in order to the printed labels (x 20, 22, ..., 38; y 5, 6, ..., 15) and a straight line is
  fitted to each axis; the largest misfit (px) widens every interval.

Points: the ink inside the plot box (clear of the axis lines) is eroded by a disc of radius 9 px:
this removes the axis lines, the dotted regression line, the text "R2 = 0.35 p<0.001" (strokes about
10 px wide) and leaves a core of each marker disc (about 31 px across). Each core is a point; a core
much larger than a single one is two touching markers, split in two by k-means (two centres along
its long axis). The centre of a point is the centroid of its core. The interval is 3 px + misfit.

Dotted line: read with read_line. Its dots are the small ink components (area 10-150 px) more than
30 px from any marker centre; a straight line is fitted through their centres, dropping those more
than 6 px off it (five passes). The line's row at each requested x is read off that fit, within the
columns where the dots run. Interval: 3 px + twice the dots' rms scatter + misfit.
"""

import numpy as np
from scipy import ndimage as ndi

INK = 128
XL = [20, 22, 24, 26, 28, 30, 32, 34, 36, 38]
YL = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def calibrate(image):
    img = np.asarray(image)[..., :3].astype(float)
    ink = img.mean(axis=2) < INK
    H, W = ink.shape
    ya0, ya1 = _runs(ink.sum(axis=0) >= 0.5 * H)[0]
    xa0, xa1 = _runs(ink.sum(axis=1) >= 0.5 * W)[-1]
    # x ticks below the axis
    bx = ink[xa1 + 3: xa1 + 12, :].any(axis=0)
    xt = [(a + b - 1) / 2.0 for a, b in _runs(bx) if b - a < 40 and a >= ya0 - 5]  # not the y labels
    if len(xt) == len(XL) - 1:
        xt = [(ya0 + ya1 - 1) / 2.0] + xt
    by = ink[:, max(ya0 - 12, 0): ya0 - 3].any(axis=1)
    by[xa0 - 3:] = False
    yt = sorted([(a + b - 1) / 2.0 for a, b in _runs(by) if b - a < 40], reverse=True)
    if len(yt) == len(YL) - 1:
        yt = [(xa0 + xa1 - 1) / 2.0] + yt
    if len(xt) != len(XL) or len(yt) != len(YL):
        raise RuntimeError(f"ticks: x {len(xt)} {xt}, y {len(yt)} {yt}")
    xt, yt = np.array(sorted(xt)), np.array(yt)
    bx_, ax_ = np.polyfit(xt, XL, 1)
    by_, ay_ = np.polyfit(yt, YL, 1)
    mx = float(np.max(np.abs((np.array(XL) - (ax_ + bx_ * xt)) / bx_)))
    my = float(np.max(np.abs((np.array(YL) - (ay_ + by_ * yt)) / by_)))
    return dict(ink=ink, ax=ax_, bx=bx_, ay=ay_, by=by_, mis=max(mx, my), mx=mx, my=my,
                ya1=ya1, xa0=xa0, nx=len(xt), ny=len(yt))


def _disc(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return xx * xx + yy * yy <= r * r


def _cores(cal):
    ink = cal["ink"].copy()
    ink[cal["xa0"] - 4:, :] = False
    ink[:, : cal["ya1"] + 4] = False
    core = ndi.binary_erosion(ink, structure=_disc(9))
    lab, n = ndi.label(core)
    objs = ndi.find_objects(lab)
    areas = ndi.sum(core, lab, range(1, n + 1))
    single = float(np.median(areas))
    pts = []
    for i in range(n):
        rr, cc = np.nonzero(lab[objs[i]] == i + 1)
        rr = rr + objs[i][0].start
        cc = cc + objs[i][1].start
        if areas[i] < 0.3 * single:
            continue
        if areas[i] > 1.6 * single:
            # two touching markers: split along the long axis
            P = np.column_stack([cc, rr]).astype(float)
            m = P.mean(axis=0)
            u, s, vt = np.linalg.svd(P - m, full_matrices=False)
            t = (P - m) @ vt[0]
            for side in (t < 0, t >= 0):
                pts.append((float(P[side, 0].mean()), float(P[side, 1].mean()), "two touching markers, split"))
        else:
            pts.append((float(cc.mean()), float(rr.mean()), ""))
    return pts, ink, single


def read_points(image, at):
    cal = calibrate(image)
    pts, _, single = _cores(cal)
    tol = 3 + cal["mis"]
    out = []
    for c, r, note in sorted(pts):
        x = cal["ax"] + cal["bx"] * c
        y = cal["ay"] + cal["by"] * r
        lo, hi = sorted([cal["ay"] + cal["by"] * (r + tol), cal["ay"] + cal["by"] * (r - tol)])
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [c, r],
                    "note": (f"marker core; {note + '; ' if note else ''}x marks {cal['nx']} misfit {cal['mx']:.2f} px, "
                             f"y marks {cal['ny']} misfit {cal['my']:.2f} px; x read to +-{abs(cal['bx']) * tol:.3f}")})
    return out


def read_line(image, at):
    cal = calibrate(image)
    pts, ink, single = _cores(cal)
    lab, n = ndi.label(ink)
    objs = ndi.find_objects(lab)
    areas = ndi.sum(ink, lab, range(1, n + 1))
    dots = []
    for i in range(n):
        if 10 <= areas[i] <= 150:
            rr, cc = np.nonzero(lab[objs[i]] == i + 1)
            c, r = cc.mean() + objs[i][1].start, rr.mean() + objs[i][0].start
            if all((c - pc) ** 2 + (r - pr) ** 2 > 30 ** 2 for pc, pr, _ in pts):
                dots.append((c, r))
    D = np.array(dots)
    # robust straight line through the dots
    keep = np.ones(len(D), bool)
    for _ in range(5):
        k, m = np.polyfit(D[keep, 0], D[keep, 1], 1)
        res = np.abs(D[:, 1] - (k * D[:, 0] + m))
        keep = res < 6
    c0, c1 = D[keep, 0].min(), D[keep, 0].max()
    rms = float(np.sqrt(np.mean(res[keep] ** 2)))
    out = []
    for xv in at:
        c = (xv - cal["ax"]) / cal["bx"]
        if not (c0 - 5 <= c <= c1 + 5):
            out.append({"x": xv, "y": None, "note": "outside the drawn line"})
            continue
        r = k * c + m
        tol = 3 + 2 * rms + cal["mis"]
        y = cal["ay"] + cal["by"] * r
        lo, hi = sorted([cal["ay"] + cal["by"] * (r + tol), cal["ay"] + cal["by"] * (r - tol)])
        out.append({"x": xv, "y": y, "lo": lo, "hi": hi, "px": [c, r],
                    "note": (f"straight line through {int(keep.sum())} dots of the dotted line (rms {rms:.2f} px), "
                             f"drawn from column {c0:.0f} to {c1:.0f}; misfit {cal['mis']:.2f} px")})
    return out
