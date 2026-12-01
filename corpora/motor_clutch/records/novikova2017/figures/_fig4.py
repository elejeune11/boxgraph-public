"""Shared reading code for Fig. 4 (PDF p. 4), a raster panel rendered at 1200 dpi.

Main panel: P(x, t) against x [a.u] for t = 10, 20, ..., 100 (left to right), each a coloured
polyline (knots about 2 a.u. apart). Calibration (see _axes.py): x from the left frame line at the
corner label -50, the drawn vertical line at x = 0 (interior columns dark over 80% of the frame
height), and the tick marks on the bottom frame found within 10 px of where the labels 25, 50, 75,
100 fall on that scale (the curves' drops to zero also stand on the frame, so candidates elsewhere
are ignored); y from the tick marks at 0.05 and 0.1 plus the frame lines at the corner labels
0 (bottom) and 0.15 (top).
Curves read, told apart by colour (sampled from the image):
  brown  t = 10:  R > 120, 70 < G < 135, B < 90, R - G > 30
  olive  t = 20:  G > 130, R > 100, G - R > 5, G - B > 60
  red    t = 100: R > 130, G < 50, B < 60
The inset (its frame found as below) is masked out. At a column c the colour's pixels in columns
c-W...c+W (W = 10 px) are grouped by rows (gaps over 20 px); groups under 15% of the pixels are
specks; with one group left, it is fitted by a straight line in (column, row) and read at c.
Interval: centre +- (3 px for the line's half width, plus 2 px, plus the y misfit).

Inset: log(DI) against log t, small black dots. Its frame is found in the upper right quarter of the
main panel (rows and columns with long runs of gray < 128). Calibration: tick marks on the inset's
bottom frame at the labels 3, 4, 5, 6 and on its left frame at -0.8, -1., -1.2, -1.4, plus the
frame lines at the corner labels -1.6 (bottom) and -0.6 (top). The dots are what is left of
gray < 128 inside the inset frame after an opening by a disk 7 px across (which removes the thin
t^-1/2 guide line and its triangle); a component is a single dot if its area lies within 0.5 to 1.6
times the median component area and its bounding box is at most 1.5 times the median dot height
in both directions (dots merged with each other are not read), and it does not come within 2 px
of a long piece (over 30 px in extent) of the ink the opening removed (a dot's own rim is short) (the guide line, its triangle and the label t^-1/2: blobs there are
the triangle's corners, pieces of the label, or dots fused to the line, and are not read). Each dot is
read at its centroid; interval in y: +- (half the dot's height / 2, plus the y misfit, plus 1 px).
"""

import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage


def _axes():
    spec = importlib.util.spec_from_file_location("novikova2017_axes", Path(__file__).with_name("_axes.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _inset(A, g, main):
    t, b = main["top"][1], main["bottom"][0]
    lft, rgt = main["left"][1], main["right"][0]
    return A.frame(g < 128, region=(t + 15, (t + b) // 2, (lft + rgt) // 2, rgt - 15))


def _mask(image, curve):
    im = image[..., :3].astype(int)
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    if curve == "brown":
        return (R > 120) & (G > 70) & (G < 135) & (B < 90) & (R - G > 30)
    if curve == "olive":
        return (G > 130) & (R > 100) & (G - R > 5) & (G - B > 60)
    if curve == "red":
        return (R > 130) & (G < 50) & (B < 60)
    raise ValueError(curve)


def _groups(v, gap):
    idx = np.flatnonzero(v)
    if idx.size == 0:
        return []
    cut = np.flatnonzero(np.diff(idx) > gap)
    return [(int(idx[a]), int(idx[z])) for a, z in zip(np.r_[0, cut + 1], np.r_[cut, idx.size - 1])]


def main_axes(A, g):
    fr = A.frame(g < 128)
    dark = g < 180
    from boxgraph.digitize import regular_ticks
    left = (fr["left"][0] + fr["left"][1]) / 2.0
    # the drawn vertical line at x = 0: interior columns dark over at least 80% of the frame height
    t, b = fr["top"][1] + 1, fr["bottom"][0]
    run = (g[t:b] < 128).sum(axis=0)
    cols = [c for c in np.flatnonzero(run >= 0.8 * (b - t)) if fr["left"][1] + 12 < c < fr["right"][0] - 12]
    zero = (min(cols) + max(cols)) / 2.0
    # tick candidates (the curves' drops to 0 also stand on the bottom frame): kept where within
    # 10 px of a label 25, 50, 75, 100 placed by the scale from the left frame (-50) and the 0 line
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
    labels = labels[2:]
    yc = [r for r in A.ticks(dark, fr, "left") if fr["top"][1] + 12 < r < fr["bottom"][0] - 12]
    yt = sorted(regular_ticks(yc, tol=8.0, min_gap=40.0), reverse=True)
    yp = [(fr["bottom"][0] + fr["bottom"][1]) / 2.0] + yt + [(fr["top"][0] + fr["top"][1]) / 2.0]
    ya = A.fit(yp, [0.0, 0.05, 0.1, 0.15], False, "y axis")
    return fr, xa, ya, labels


def read_main(image, at, spec):
    A = _axes()
    g = A.gray(image)
    fr, xa, ya, labels = main_axes(A, g)
    ins = _inset(A, g, fr)
    mask = _mask(image, spec["curve"])
    keep = np.zeros_like(mask)
    keep[fr["top"][1] + 4:fr["bottom"][0] - 4, fr["left"][1] + 4:fr["right"][0] - 4] = True
    # the inset with its labels: below the main frame top, from 250 px left of the inset frame,
    # down to 230 px below the inset frame (its x labels and title)
    keep[:ins["bottom"][1] + 230, ins["left"][0] - 250:] = False
    mask &= keep
    W = 10
    out = []
    for x in at:
        c = int(round(A.to_pixel(xa, x)))
        cols = np.arange(c - W, c + W + 1)
        sub = mask[:, cols]
        per = sub.sum(axis=1)
        tot = float(per.sum())
        grp = [(a, z) for a, z in _groups(per > 0, 20) if per[a:z + 1].sum() >= 0.15 * max(tot, 1.0)]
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
                    "note": f"{spec['curve']}; slope {s:.2f}; x ticks {labels}; "
                            f"x misfit {xa['misfit']:.1f} px, y misfit {ya['misfit']:.1f} px"})
    return out


def read_inset(image, at, spec):
    A = _axes()
    g = A.gray(image)
    fr = A.frame(g < 128)
    ins = _inset(A, g, fr)
    xa, ya, _, _ = A.calibrate(g < 180, ins, [3, 4, 5, 6], [-0.8, -1.0, -1.2, -1.4], None, (-1.6, -0.6))
    ink = g < 128
    inside = np.zeros_like(ink)
    inside[ins["top"][1] + 3:ins["bottom"][0] - 3, ins["left"][1] + 3:ins["right"][0] - 3] = True
    ink &= inside
    yy, xx = np.mgrid[-3:4, -3:4]
    blobs = ndimage.binary_opening(ink, structure=(xx * xx + yy * yy) <= 9)
    # ink the opening removed: the guide line, its triangle and the label t^-1/2. A blob touching it
    # (within 4 px) is a corner of the triangle, a piece of the label, or a dot fused to the line.
    thin = ink & ~blobs
    tl, tn = ndimage.label(thin, structure=np.ones((3, 3)))
    long_ = np.zeros(tn + 1, bool)
    for k, s in enumerate(ndimage.find_objects(tl), start=1):
        # a dot's own rim, left by the opening, is short; the line, triangle and label are long
        long_[k] = max(s[0].stop - s[0].start, s[1].stop - s[1].start) > 30
    thin = long_[tl]
    lab, n = ndimage.label(blobs)
    if n == 0:
        return []
    near_thin = ndimage.binary_dilation(thin, iterations=2)
    touching = set(np.unique(lab[near_thin & (lab > 0)]).tolist())
    sl = ndimage.find_objects(lab)
    area = np.array([int((lab[s] == k + 1).sum()) for k, s in enumerate(sl)])
    hgt = np.array([s[0].stop - s[0].start for s in sl])
    wid = np.array([s[1].stop - s[1].start for s in sl])
    ma, mh = float(np.median(area)), float(np.median(hgt))
    out = []
    for k, s in enumerate(sl):
        if not (0.5 * ma <= area[k] <= 1.6 * ma and hgt[k] <= 1.5 * mh and wid[k] <= 1.5 * mh):
            continue
        if k + 1 in touching:
            continue
        rr, cc = np.nonzero(lab[s] == k + 1)
        r, c = float(rr.mean() + s[0].start), float(cc.mean() + s[1].start)
        half = hgt[k] / 4.0 + ya["misfit"] + 1.0
        v1, v2 = A.to_value(ya, r - half), A.to_value(ya, r + half)
        out.append({"x": A.to_value(xa, c), "y": A.to_value(ya, r), "lo": min(v1, v2), "hi": max(v1, v2),
                    "px": [c, r], "px_lo": r - half, "px_hi": r + half,
                    "note": f"dot of {area[k]} px; x misfit {xa['misfit']:.1f} px, y misfit {ya['misfit']:.1f} px"})
    return sorted(out, key=lambda d: d["x"])
