"""Shared reading code for Fig. 3 (PDF p. 3), a raster panel (300 dpi, upsampled 4 x at 1200 dpi).

Main panel: DI_x against t [hrs]. Calibration (see _axes.py): x from the tick marks at 2...10 on the
bottom frame plus the frame lines at the corner labels 0 and 12; y from the tick marks at 0, 0.05,
0.1 on the left frame plus the top frame line at the corner label 0.15 (the label 0 stands at a
tick a little above the bottom frame line).
Curves are told apart by colour:
  black   the black line with black dots (constant v_c = 50 um/h): gray < 110, unsaturated
  red     the red dashed line (v_c rising 20 -> 80 um/h): R - G > 60 and R - B > 60
  blue    the blue dashed line (v_c falling 80 -> 20 um/h): B - R > 60 and B - G > 30
The inset with its labels and axis titles (everything below 12 px above the inset frame found as
below, from 330 px left of that frame to the right) is masked out; the curves pass above it. At a column c the curve's
pixels in columns c-W...c+W (W = 24 px, longer than a dash gap) are fitted by a straight line in
(column, row) and read at c; at the right frame the window is one-sided. The pixels are first
grouped by rows (gaps over 30 px); groups holding under 15% of the window's pixels are specks (the
dark anti-aliased edges of the other curves) and are dropped; if more than one group is left the
position is not read. Interval: the fitted
centre +- (2 px for the 4 px block, plus 4 px for the line's own thickness and dot scatter, plus
the y calibration misfit).

Inset: <v_d> [um/hr] against d tau_p/dx [hrs/mm] on a log axis, six black points joined by a thin
gray line. The inset frame is gray (about 175): its sides are the rows and columns of the lower right three
quarters of the main panel whose longest run of gray < 215 is at least 60% of the longest.
The inset has no tick marks, so its axes are calibrated on the printed labels: the y labels 0, 2,
4, 6, 8, 10 (dark glyphs left of the inset frame, grouped by rows; the centre of each group's
bounding box) and the x labels 10^0, 10^1, 10^2, 10^3 (dark glyphs below the frame, grouped by
columns; the centre of each group's bounding box, superscript included, as Mathematica centres a
label on its tick). x is fitted in log10. The points are the components of gray < 90 inside the
inset frame of at least 150 px (the joining line is lighter and thin); each is read at its
centroid. Interval in y: +- (the component's half height / 2, plus the label-calibration misfit,
plus 2 px). The x of each point is reported as read (a gradient the paper does not list in the
caption for the inset).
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


def _inset_frame(A, g, main):
    t, b = main["top"][1], main["bottom"][0]
    lft, rgt = main["left"][1], main["right"][0]
    # the lower right three quarters of the main panel: below the flat tops of the curves
    return A.frame(g < 215, region=(t + (b - t) // 4, b - 10, (lft + rgt) // 2, rgt - 10))


def _groups_1d(mask_any, gap):
    idx = np.flatnonzero(mask_any)
    if idx.size == 0:
        return []
    cut = np.flatnonzero(np.diff(idx) > gap)
    return [(int(idx[a]), int(idx[z])) for a, z in zip(np.r_[0, cut + 1], np.r_[cut, idx.size - 1])]


def _colour_mask(image, curve):
    im = image[..., :3].astype(int)
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    g = im.mean(axis=2)
    if curve == "black":
        return (g < 110) & (im.max(axis=2) - im.min(axis=2) < 40)
    if curve == "red":
        return (R - G > 60) & (R - B > 60)
    if curve == "blue":
        return (B - R > 60) & (B - G > 30)
    raise ValueError(curve)


def read_main(image, at, spec):
    A = _axes()
    g = A.gray(image)
    fr = A.frame(g < 128)
    xa, ya, _, _ = A.calibrate(g < 180, fr, [2, 4, 6, 8, 10], [0, 0.05, 0.1], (0, 12), (None, 0.15))
    ins = _inset_frame(A, g, fr)
    mask = _colour_mask(image, spec["curve"])
    t0, b0 = fr["top"][1] + 6, fr["bottom"][0] - 6
    l0, r0 = fr["left"][1] + 6, fr["right"][0] - 6
    keep = np.zeros_like(mask)
    keep[t0:b0, l0:r0] = True
    # the inset with its labels and axis titles: below its top edge, from 330 px left of its frame
    keep[ins["top"][0] - 12:, ins["left"][0] - 330:] = False
    mask = mask & keep
    W = 24
    out = []
    for x in at:
        c = int(round(A.to_pixel(xa, x)))
        cols = np.arange(max(c - W, l0), min(c + W + 1, r0))
        if cols.size < W:
            cols = np.arange(min(c, r0) - 2 * W, min(c, r0))
        sub = mask[:, cols]
        per_row = sub.sum(axis=1)
        grp = _groups_1d(per_row > 0, 30)
        tot = float(per_row.sum())
        # specks (dark anti-aliased edges of the other colours) are groups under 15% of the pixels
        grp = [(a, z) for a, z in grp if per_row[a:z + 1].sum() >= 0.15 * tot]
        if len(grp) != 1:
            out.append({"x": x, "y": None, "note": f"{len(grp)} groups of this colour in the window"})
            continue
        sub = sub.copy()
        sub[:grp[0][0]] = False
        sub[grp[0][1] + 1:] = False
        rr, cc = np.nonzero(sub)
        cc = cols[cc]
        if rr.size < 20:
            out.append({"x": x, "y": None, "note": "too few pixels of this colour (hidden under another curve)"})
            continue
        s, m = np.polyfit(cc - c, rr, 1)
        half = 2.0 + 4.0 + ya["misfit"]
        y = A.to_value(ya, m)
        v1, v2 = A.to_value(ya, m - half), A.to_value(ya, m + half)
        out.append({"x": x, "y": y, "lo": min(v1, v2), "hi": max(v1, v2), "px": [float(c), float(m)],
                    "px_lo": float(m - half), "px_hi": float(m + half),
                    "note": f"{spec['curve']}; {rr.size} px in window; slope {s:.2f}; "
                            f"x misfit {xa['misfit']:.1f} px, y misfit {ya['misfit']:.1f} px"})
    return out


def _label_centres(dark, rows, cols, axis, gap):
    """Centres of the bounding boxes of label groups in the strip rows x cols; grouped along `axis`
    (0: by rows, for y labels; 1: by columns, for x labels)."""
    sub = dark[rows[0]:rows[1], cols[0]:cols[1]]
    lab, n = ndimage.label(sub)
    sizes = ndimage.sum(sub, lab, index=np.arange(1, n + 1))
    keep = np.isin(lab, np.flatnonzero(sizes >= 30) + 1)
    grp = _groups_1d(keep.any(axis=1 - axis), gap)
    out = []
    for a, z in grp:
        if axis == 0:
            part = keep[a:z + 1]
            cs = np.flatnonzero(part.any(axis=0))
            out.append(((a + z) / 2.0 + rows[0], (cs.min() + cs.max()) / 2.0 + cols[0]))
        else:
            part = keep[:, a:z + 1]
            rs = np.flatnonzero(part.any(axis=1))
            out.append(((a + z) / 2.0 + cols[0], (rs.min() + rs.max()) / 2.0 + rows[0]))
    return out


def read_inset(image, at, spec):
    A = _axes()
    g = A.gray(image)
    main = A.frame(g < 128)
    ins = _inset_frame(A, g, main)
    dark = g < 128
    it, ib = ins["top"][0], ins["bottom"][1]
    il, ir = ins["left"][0], ins["right"][1]
    # y labels: the column of glyphs just left of the inset frame (the axis title is further left)
    ylab = _label_centres(dark, (it - 40, ib + 60), (il - 130, il - 4), 0, 12)
    ylab = [p for p in ylab][-6:]
    xlab = _label_centres(dark, (ib + 6, ib + 150), (il - 80, ir + 80), 1, 30)
    yv = [10, 8, 6, 4, 2, 0]
    ya = A.fit([p[0] for p in ylab], yv, False, "inset y")
    xv = [1, 10, 100, 1000]
    xa = A.fit([p[0] for p in xlab], xv, True, "inset x")
    pts = (g < 90)
    inside = np.zeros_like(pts)
    inside[ins["top"][1] + 4:ins["bottom"][0] - 4, ins["left"][1] + 4:ins["right"][0] - 4] = True
    pts &= inside
    lab, n = ndimage.label(pts)
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        area = int((lab[sl] == k).sum())
        if area < 150:
            continue
        rr, cc = np.nonzero(lab == k)
        r, c = float(rr.mean()), float(cc.mean())
        h = (rr.max() - rr.min() + 1) / 2.0
        half = h / 2.0 + ya["misfit"] + 2.0
        x = A.to_value(xa, c)
        y = A.to_value(ya, r)
        v1, v2 = A.to_value(ya, r - half), A.to_value(ya, r + half)
        out.append({"x": x, "y": y, "lo": min(v1, v2), "hi": max(v1, v2), "px": [c, r],
                    "px_lo": r - half, "px_hi": r + half,
                    "note": f"point of {area} px; x from labels (misfit {xa['misfit']:.1f} px), "
                            f"y from labels (misfit {ya['misfit']:.1f} px)"})
    return sorted(out, key=lambda d: d["x"])
