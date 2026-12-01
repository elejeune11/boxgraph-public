"""Shared reading code for the Erratum's Fig. 1 (PDF p. 6), rendered at 1200 dpi.

P(x, t) against x [a.u] at t = 20, 40, 60, 80, 100: solid lines (Eqs. E2) and dots (discrete
walker), one colour per time (left to right): olive, green, blue, purple, red.

Calibration (see _axes.py): x from the left frame line at the corner label -50, the drawn vertical
line at x = 0 (interior columns black - gray < 100, unsaturated - over 80% of the frame height; the
coloured spikes also run the full height) and the tick marks on the bottom
frame within 10 px of where the labels 25, 50, 75, 100 fall on that scale (the lines' drops to zero
also stand on the frame); y from the frame lines at the corner labels 0 (bottom) and 0.05 (top)
plus the tick marks found on the left frame, each matched to the nearest label 0.01 ... 0.04 on the
corner-to-corner scale (within 10 px; the tick at 0.01 is not found, the others are).

Colours (sampled from the image):
  olive  t = 20:  R > 100, G > 140, B < 100, G - R < 70
  green  t = 40:  G > 130, R < 90, G - B > 50
  blue   t = 60:  B > 120, R < 60, G < 120
  purple t = 80:  R > 90, B > 120, G < 70
  red    t = 100: R > 130, G < 50, B < 60
Dots: the colour's pixels after an opening by a disk 15 px across (which removes the lines); each
component whose area is 0.6 to 1.5 times the median dot area of that colour is one dot, read at
its centroid (smaller or larger components are dots partly covered by, or fused with, others and
are not read). Dots within 30 px of the bottom frame (P = 0, all colours drawn over each other) are
not read, nor is the dot at the front (x within 1.5 a.u. of v_c t, the curve's time from the
caption): it holds the walkers that never turned, and its height is set by the unstated bin width.
Interval in y: +- (the dot's height / 4, plus the y misfit, plus 1 px).
Lines: the colour's pixels farther than 6 px from any dot of any colour. At a column c the pixels in
c-W...c+W (W = 8 px) are grouped by rows (gaps over 20 px; groups under 15% of the pixels dropped);
with one group left it is fitted by a straight line in (column, row) and read at c. Interval:
centre +- (3 px for the line's half width, plus 2 px, plus the y misfit).
"""

import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage

COLOURS = ("olive", "green", "blue", "purple", "red")


def _axes():
    spec = importlib.util.spec_from_file_location("novikova2017_axes", Path(__file__).with_name("_axes.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _mask(image, curve):
    im = image[..., :3].astype(int)
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    if curve == "olive":
        return (R > 100) & (G > 140) & (B < 100) & (G - R < 70)
    if curve == "green":
        return (G > 130) & (R < 90) & (G - B > 50)
    if curve == "blue":
        return (B > 120) & (R < 60) & (G < 120)
    if curve == "purple":
        return (R > 90) & (B > 120) & (G < 70)
    if curve == "red":
        return (R > 130) & (G < 50) & (B < 60)
    raise ValueError(curve)


def axes(A, image):
    from boxgraph.digitize import regular_ticks
    g = A.gray(image)
    fr = A.frame(g < 128)
    dark = g < 180
    left = (fr["left"][0] + fr["left"][1]) / 2.0
    t, b = fr["top"][1] + 1, fr["bottom"][0]
    # black (unsaturated) only: the coloured spikes also run the full height
    im = image[..., :3].astype(int)
    black = (g < 100) & (im.max(axis=2) - im.min(axis=2) < 40)
    run = black[t:b].sum(axis=0)
    cols = [c for c in np.flatnonzero(run >= 0.8 * (b - t)) if fr["left"][1] + 12 < c < fr["right"][0] - 12]
    zero = (min(cols) + max(cols)) / 2.0
    scale = (zero - left) / 50.0
    cand = [c for c in A.ticks(dark, fr, "bottom") if fr["left"][1] + 12 < c < fr["right"][0] - 12]
    pix, labels = [left, zero], [-50, 0]
    for v in (25, 50, 75, 100):
        p = zero + v * scale
        near = [c for c in cand if abs(c - p) <= 10]
        if near:
            pix.append(min(near, key=lambda c: abs(c - p)))
            labels.append(v)
    xa = A.fit(pix, labels, False, "x axis")
    yc = [r for r in A.ticks(dark, fr, "left") if fr["top"][1] + 12 < r < fr["bottom"][0] - 12]
    yt = sorted(regular_ticks(yc, tol=8.0, min_gap=40.0), reverse=True)
    bot = (fr["bottom"][0] + fr["bottom"][1]) / 2.0
    top = (fr["top"][0] + fr["top"][1]) / 2.0
    # ticks matched to the nearest label 0.01 ... 0.04 on the corner-to-corner scale (within 10 px)
    yp, yv = [bot], [0.0]
    for r in yt:
        k = round((bot - r) / (bot - top) * 5)
        if 1 <= k <= 4 and abs(bot - k * (bot - top) / 5 - r) <= 10:
            yp.append(r)
            yv.append(0.01 * k)
    ya = A.fit(yp + [top], yv + [0.05], False, "y axis")
    return fr, xa, ya, labels[2:]


def _inside(fr, shape):
    m = np.zeros(shape, bool)
    m[fr["top"][1] + 4:fr["bottom"][0] - 4, fr["left"][1] + 4:fr["right"][0] - 4] = True
    return m


def _dots(image, curve, inside):
    yy, xx = np.mgrid[-7:8, -7:8]
    return ndimage.binary_opening(_mask(image, curve) & inside, structure=(xx * xx + yy * yy) <= 49)


def read_dots(image, at, spec):
    A = _axes()
    g = A.gray(image)
    fr, xa, ya, _ = axes(A, image)
    inside = _inside(fr, g.shape)
    blobs = _dots(image, spec["curve"], inside)
    lab, n = ndimage.label(blobs)
    if n == 0:
        return []
    sl = ndimage.find_objects(lab)
    area = np.array([int((lab[s] == k + 1).sum()) for k, s in enumerate(sl)])
    ma = float(np.median(area))
    out = []
    for k, s in enumerate(sl):
        if not (0.6 * ma <= area[k] <= 1.5 * ma):
            continue
        rr, cc = np.nonzero(lab[s] == k + 1)
        r, c = float(rr.mean() + s[0].start), float(cc.mean() + s[1].start)
        if r > fr["bottom"][0] - 30:
            continue
        if A.to_value(xa, c) > spec["front"] - 1.5:
            continue  # the dot at the front x = v_c t: the ballistic spike, its height set by the binning
        h = s[0].stop - s[0].start
        half = h / 4.0 + ya["misfit"] + 1.0
        v1, v2 = A.to_value(ya, r - half), A.to_value(ya, r + half)
        out.append({"x": A.to_value(xa, c), "y": A.to_value(ya, r), "lo": min(v1, v2), "hi": max(v1, v2),
                    "px": [c, r], "px_lo": r - half, "px_hi": r + half,
                    "note": f"{spec['curve']} dot of {area[k]} px; x misfit {xa['misfit']:.1f} px, "
                            f"y misfit {ya['misfit']:.1f} px"})
    return sorted(out, key=lambda d: d["x"])


def read_line(image, at, spec):
    A = _axes()
    g = A.gray(image)
    fr, xa, ya, labels = axes(A, image)
    inside = _inside(fr, g.shape)
    alldots = np.zeros(g.shape, bool)
    for cv in COLOURS:
        alldots |= _dots(image, cv, inside)
    mask = _mask(image, spec["curve"]) & inside & ~ndimage.binary_dilation(alldots, iterations=6)
    W = 8
    out = []
    for x in at:
        c = int(round(A.to_pixel(xa, x)))
        cols = np.arange(c - W, c + W + 1)
        sub = mask[:, cols]
        per = sub.sum(axis=1)
        tot = float(per.sum())
        idx = np.flatnonzero(per > 0)
        grp = []
        if idx.size:
            cut = np.flatnonzero(np.diff(idx) > 20)
            grp = [(int(idx[a]), int(idx[z])) for a, z in zip(np.r_[0, cut + 1], np.r_[cut, idx.size - 1])]
            grp = [(a, z) for a, z in grp if per[a:z + 1].sum() >= 0.15 * tot]
        if len(grp) != 1 or tot < 8:
            out.append({"x": x, "y": None, "note": f"{len(grp)} groups of this colour ({int(tot)} px)"})
            continue
        sub = sub.copy()
        sub[:grp[0][0]] = False
        sub[grp[0][1] + 1:] = False
        rr, cc = np.nonzero(sub)
        s, m = np.polyfit(cols[cc] - c, rr, 1)
        half = 3.0 + 2.0 + ya["misfit"]
        v1, v2 = A.to_value(ya, m - half), A.to_value(ya, m + half)
        out.append({"x": x, "y": A.to_value(ya, m), "lo": min(v1, v2), "hi": max(v1, v2),
                    "px": [float(c), float(m)], "px_lo": float(m - half), "px_hi": float(m + half),
                    "note": f"{spec['curve']} line; slope {s:.2f}; x ticks {labels}; "
                            f"x misfit {xa['misfit']:.1f} px, y misfit {ya['misfit']:.1f} px"})
    return out
