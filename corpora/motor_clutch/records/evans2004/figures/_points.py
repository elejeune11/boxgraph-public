"""Shared reading code for the point plots of evans2004 (Figs. 1D, 3A, 5A-B, Supp. Fig. 6A).

Calibration, from the image: the x axis line is the lowest long dark row and the y axis line
the leftmost long dark column. Each tick the reading file names, with its printed label, has a
rough position that only sets a search window (+-WIN px); the tick is the centroid of the ink
in a band just outside the axis line (below the x axis, left of the y axis). Each axis is fitted
through its ticks (linear or log10, boxgraph.digitize.Axis); the misfit is reported and widens
every interval.

Markers are connected regions of a colour mask: solid markers survive an opening that removes
lines; open markers are found as the holes they enclose. A marker's value is the centre of its
bounding box; the interval spans a sixth of the marker's height either way (the centroid of a
triangle lies a sixth of its height from the box centre, and the paper does not say which one
the plotting program used), plus half a pixel of blur and the calibration misfit.
Error bars are dark vertical runs above and below the marker at its centre column; each end is
the outermost dark row of that run (the cap), and an end hidden inside the marker is reported
as at most the marker's edge.
"""
import numpy as np
from scipy import ndimage

from boxgraph.digitize import Axis

WIN = 40


def _runs(v, gap=0):
    out, s, last = [], None, None
    for i, x in enumerate(list(v) + [False] * (gap + 1)):
        if x:
            if s is None:
                s = i
            last = i
        elif s is not None and i - last > gap:
            out.append((s, last + 1))
            s = None
    return out


def dark_mask(image, level=140):
    im = image.astype(float)
    # neutral ink only: the navy curves (e.g. 40, 40, 80) are not dark ink
    return (im.max(axis=2) < level) & (im.max(axis=2) - im.min(axis=2) < 28)


def axes(image, y_axis_max_col=None):
    dark = dark_mask(image)
    H, W = dark.shape
    lens = {r: max((e - s for s, e in _runs(dark[r], gap=4)), default=0) for r in range(H // 3, H)}
    best = max(lens.values())
    xr = max(r for r, n in lens.items() if n >= 0.85 * best)
    rows = [xr]
    while rows[0] - 1 in lens and lens[rows[0] - 1] >= 0.8 * best:
        rows.insert(0, rows[0] - 1)
    limit = y_axis_max_col or W // 2
    clen = {c: max((e - s for s, e in _runs(dark[:rows[-1] + 1, c], gap=4)), default=0) for c in range(limit)}
    cbest = max(clen.values())
    yc = min(c for c, n in clen.items() if n >= 0.85 * cbest)
    cols = [yc]
    while cols[-1] + 1 in clen and clen[cols[-1] + 1] >= 0.8 * cbest:
        cols.append(cols[-1] + 1)
    return (rows[0], rows[-1]), (cols[0], cols[-1])


def _refine(profile, lo_idx):
    d = profile.max() - profile
    if d.max() < 25:
        return None
    sel = d >= 0.5 * d.max()
    k = int(np.argmax(d))
    a, b = k, k
    while a - 1 >= 0 and sel[a - 1]:
        a -= 1
    while b + 1 < len(sel) and sel[b + 1]:
        b += 1
    idx = np.arange(a, b + 1)
    return lo_idx + float((idx * d[idx]).sum() / d[idx].sum())


def calibrate(image, x_marks, y_marks, x_scale="linear", y_scale="linear", band=12, y_axis_max_col=None,
              x_ticks_above=False):
    (xr0, xr1), (yc0, yc1) = axes(image, y_axis_max_col)
    gray = image.astype(float).mean(axis=2)
    xm, ym = [], []
    # x ticks below the axis line, or above it (inward ticks, Supp. Fig. 6A)
    rb0, rb1 = (xr0 - 2 - band, xr0 - 2) if x_ticks_above else (xr1 + 2, xr1 + 2 + band)
    for approx, value in x_marks:
        c0 = int(approx - WIN)
        p = _refine(gray[rb0:rb1, c0:int(approx + WIN)].mean(axis=0), c0)
        if p is not None:
            xm.append((p, float(value)))
    for approx, value in y_marks:
        r0 = int(approx - WIN)
        p = _refine(gray[r0:int(approx + WIN), yc0 - 1 - band:yc0 - 1].mean(axis=1), r0)
        if p is not None:
            ym.append((p, float(value)))
    if len(xm) < 2 or len(ym) < 2:
        raise RuntimeError(f"ticks not found: x {xm} y {ym}")
    xa, ya = Axis(x_scale, xm), Axis(y_scale, ym)
    return {"x": xa, "y": ya, "mis_x": max(xa.residual_px, 0.5), "mis_y": max(ya.residual_px, 0.5),
            "xr": (xr0, xr1), "yc": (yc0, yc1)}


def colour_mask(image, kind):
    im = image.astype(float)
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    if kind == "red":  # saturated red: filled markers and lines
        return (R > 150) & (G < 110) & (B < 110) & (R - G > 80)
    if kind == "red_outline":  # also the paler blur of thin red outlines
        return (R > 150) & (R - G > 60) & (R - B > 60)
    if kind == "green":
        return (G > 80) & (G - R > 40) & (G - B > 20)
    if kind == "navy":  # dark blue curves and circles, and their blur
        return (B > 70) & (B - R > 35) & (B - G > 35)
    if kind == "anyred":  # dark red dots, red dashes and red outlines, and their blur
        return (R > 80) & (R - G > 40) & (R - B > 40)
    if kind == "navy_faint":  # the thinner navy circles of Fig. 5B, which blur toward grey
        return (B > 60) & (B - R > 20) & (B - G > 20)
    if kind == "blue":
        return (B > 110) & (B - R > 50) & (B - G > 30)
    raise ValueError(kind)


def solid_markers(mask, size, min_area):
    """Filled markers: what survives an opening by a square of `size` px (lines are thinner)."""
    opened = ndimage.binary_opening(mask, structure=np.ones((size, size), bool))
    lab, n = ndimage.label(opened)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        area = int((lab[sl] == i).sum())
        if area >= min_area:
            out.append((sl[0].start, sl[0].stop, sl[1].start, sl[1].stop))
    return out


def open_markers(mask, min_hole, max_hole, close=0, also=None, min_dim=0):
    """Outlined markers: the holes their outlines enclose; the marker is the outline around it.
    `also` (e.g. the dark error bars crossing an outline) helps close the outline; a hole counts
    only if the ring around it is mostly the marker's colour."""
    m = mask | also if also is not None else mask
    m = ndimage.binary_closing(m, structure=np.ones((close, close), bool)) if close else m
    holes = ndimage.binary_fill_holes(m) & ~m
    lab, n = ndimage.label(holes)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        area = int((lab[sl] == i).sum())
        ring = ndimage.binary_dilation(lab == i, iterations=6) & ~(lab == i)
        dims_ok = min(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) >= min_dim
        if min_hole <= area <= max_hole and dims_ok and mask[ring].mean() > 0.4:
            # grow the hole until it takes in its outline
            filled = ndimage.binary_dilation(lab == i, iterations=14) & (m | (lab == i))
            rr, cc = np.where(filled)
            out.append((rr.min(), rr.max() + 1, cc.min(), cc.max() + 1))
    return out


def outline_markers(mask, lo, hi, close=5):
    """Outlined markers drawn over clutter (error bars, other markers): connected regions of the
    marker colour, after a small closing, whose bounding box is marker-sized in both directions.
    Merged or broken markers fall outside the size range and are left out."""
    m = ndimage.binary_closing(mask, structure=np.ones((close, close), bool))
    lab, n = ndimage.label(m)
    out = []
    for sl in ndimage.find_objects(lab):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if lo <= h <= hi and lo <= w <= hi:
            out.append((sl[0].start, sl[0].stop, sl[1].start, sl[1].stop))
    return out


def error_bar(dark, col, top, bottom, gap=3, min_len=6):
    """Rows of the error-bar ends above `top` and below `bottom` at a column (None if no bar)."""
    H = dark.shape[0]
    c0, c1 = int(col) - 2, int(col) + 3

    def climb(start, step):
        r, last, g, n = start, None, 0, 0
        while 0 <= r < H:
            if dark[r, c0:c1].any():
                last, g = r, 0
                n += 1
            else:
                g += 1
                # before the bar is met, allow the white margin between marker and bar
                if g > (gap if last is not None else 4 * gap):
                    break
            r += step
        return last if n >= min_len else None
    return climb(int(top) - 1, -1), climb(int(bottom), +1)


def read_line(mask, cal, at, note, max_thick=40, near=None):
    """A drawn line at given x values: the centre of the thinnest run of the mask in that
    column (markers are thicker than the line); `near` (a function of x giving a pixel row)
    picks among runs when several are line-like. Interval: half the line's thickness plus
    half a pixel and the calibration misfit."""
    out = []
    for x in at:
        c = int(round(cal["x"].to_pixel(x)))
        runs = [(s, e) for s, e in _runs(mask[:, c], gap=2) if e - s <= max_thick]
        if near is not None and runs:
            runs = sorted(runs, key=lambda se: abs((se[0] + se[1]) / 2 - near(x)))[:1]
        if not runs:
            out.append({"x": x, "y": None, "note": "line not found in this column"})
            continue
        s, e = min(runs, key=lambda se: se[1] - se[0])
        rc = (s + e - 1) / 2.0
        err = (e - s) / 2.0 + 0.5 + cal["mis_y"]
        lo, hi = sorted([cal["y"].to_value(rc + err), cal["y"].to_value(rc - err)])
        out.append({"x": x, "y": cal["y"].to_value(rc), "lo": lo, "hi": hi, "px": [c, rc],
                    "px_lo": rc - err, "px_hi": rc + err, "note": note})
    return out


def read_curve(mask, cal, at, note, half=24, win=None, min_px=12):
    """A solid, dashed or dotted curve at given x values: the mask's pixels within +-`half`
    columns of x (and, if `win` gives one, within a band of y values: a search window that
    keeps out labels and other curves) are fitted with a straight line in pixel space, which
    is evaluated at x. Interval: half the curve's thickness, half a pixel, the fit's rms and
    the calibration misfit."""
    H, W = mask.shape
    out = []
    for x in at:
        c = cal["x"].to_pixel(x)
        c0, c1 = max(0, int(c - half)), min(W, int(c + half) + 1)
        r0, r1 = 0, H
        if win is not None and win(x) is not None:
            ylo, yhi = win(x)
            ra, rb = cal["y"].to_pixel(yhi), cal["y"].to_pixel(ylo)
            r0, r1 = max(0, int(min(ra, rb))), min(H, int(max(ra, rb)) + 1)
        rr, cc = np.where(mask[r0:r1, c0:c1])
        if len(rr) < min_px:
            out.append({"x": x, "y": None, "note": "curve not found near this x"})
            continue
        rr, cc = rr + r0, cc + c0
        # thickness: the mean vertical extent of the curve in a column
        thick = np.mean([rr[cc == k].max() - rr[cc == k].min() + 1 for k in np.unique(cc)])
        if len(np.unique(cc)) >= 3:
            b, a = np.polyfit(cc, rr, 1)
            fit = a + b * cc
            rms = float(np.sqrt(np.mean((rr - fit) ** 2)))
            rc = a + b * c
            rms = max(0.0, rms - thick / np.sqrt(12))  # the spread a thick line has anyway
        else:
            rc, rms = float(np.mean(rr)), 0.0
        err = thick / 2.0 + 0.5 + rms + cal["mis_y"]
        lo, hi = sorted([cal["y"].to_value(rc + err), cal["y"].to_value(rc - err)])
        out.append({"x": x, "y": cal["y"].to_value(rc), "lo": lo, "hi": hi, "px": [c, rc],
                    "px_lo": rc - err, "px_hi": rc + err, "note": note})
    return out


def point(cal, box, note, dark=None, bars=True):
    r0, r1, c0, c1 = box
    xc, yc = (c0 + c1 - 1) / 2.0, (r0 + r1 - 1) / 2.0
    h = r1 - r0
    err = h / 6.0 + 0.5 + cal["mis_y"]
    y = cal["y"].to_value(yc)
    lo, hi = sorted([cal["y"].to_value(yc + err), cal["y"].to_value(yc - err)])
    rec = {"x": cal["x"].to_value(xc), "y": y, "lo": lo, "hi": hi, "px": [xc, yc],
           "px_lo": yc - err, "px_hi": yc + err, "note": note}
    if bars and dark is not None:
        up, down = error_bar(dark, xc, r0, r1)
        w = 1.0 + cal["mis_y"]
        if up is not None or down is not None:
            # an end hidden in the marker is at most the marker's edge
            up_row = up if up is not None else r0
            down_row = down if down is not None else r1 - 1
            vhi, vlo = cal["y"].to_value(up_row), cal["y"].to_value(down_row)
            pw = abs(cal["y"].to_value(up_row - w) - vhi)
            rec.update(bar_hi=max(vhi, y), bar_lo=min(vlo, y), bar_hi_outer=max(vhi, y) + pw,
                       bar_lo_outer=min(vlo, y) - pw)
            rec["note"] += "; error bar ends at the caps" + ("" if (up is not None and down is not None)
                                                             else " (one end hidden in the marker: its edge)")
        else:
            rec["note"] += "; no error bar outside the marker"
    return rec
