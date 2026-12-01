"""Shared reading code for chen2012 figures (Figs. 4-6, all GraphPad-style panels).

Everything is found in the image: the axis lines, their major ticks (matched in
order to the printed tick labels each reading names), coloured markers (open or
filled, told apart by whether the marker's inside is ink), and dashed fit lines
(the dashes of one colour fitted locally by a straight line in axis units).
"""

from __future__ import annotations

import math

import numpy as np
from scipy import ndimage

from boxgraph.digitize import Axis, regular_ticks


# --------------------------------------------------------------------------- axes

def _runs(v):
    """(start, end) of runs of True in a 1-D boolean array."""
    d = np.diff(np.concatenate([[0], v.astype(int), [0]]))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def dark(img, thr=110):
    return img.astype(float).mean(axis=2) < thr


def axis_lines(img):
    """Row of the x axis (lowest long dark row), column of the y axis (leftmost long dark column),
    and their half thicknesses."""
    d = dark(img)
    H, W = d.shape
    rowlen = np.array([max((e - s for s, e in _runs(d[r])), default=0) for r in range(H)])
    rows = np.nonzero(rowlen >= 0.5 * rowlen.max())[0]
    xr_hi = rows.max()
    xr_rows = [r for r in rows if xr_hi - r < 15]
    collen = np.array([max((e - s for s, e in _runs(d[:, c])), default=0) for c in range(W)])
    cols = np.nonzero(collen >= 0.5 * collen.max())[0]
    yc_lo = cols.min()
    yc_cols = [c for c in cols if c - yc_lo < 15]
    xr = (min(xr_rows) + max(xr_rows)) / 2 + 0.5
    yc = (min(yc_cols) + max(yc_cols)) / 2 + 0.5
    return xr, (max(xr_rows) - min(xr_rows) + 1) / 2, yc, (max(yc_cols) - min(yc_cols) + 1) / 2


def _tick_clusters(profile, minlen):
    """Clusters of positions where a tick of at least minlen px stands; (centre, length)."""
    out = []
    for s, e in _runs(profile >= minlen):
        seg = profile[s:e]
        out.append(((s + e - 1) / 2 + 0.5, float(seg.max())))
    return out


def ticks(img, side, reach=60, minlen=10, major_only=False):
    """Major tick positions of the x axis (side='x', ticks below it) or the y axis (side='y',
    ticks to its left): the longest class of tick marks."""
    d = dark(img)
    xr, xh, yc, yh = axis_lines(img)
    if side == "x":
        r0 = int(xr + xh + 1)
        band = d[r0:r0 + reach, :]
        # length of the dark run starting at the axis, per column
        prof = np.array([_first_run(band[:, c]) for c in range(band.shape[1])], float)
        prof[: int(yc - yh - 2)] = 0  # left of the y axis: labels
    else:
        c1 = int(yc - yh - 1)
        band = d[:, max(0, c1 - reach):c1][:, ::-1]
        prof = np.array([_first_run(band[r, :]) for r in range(band.shape[0])], float)
        prof[int(xr - xh - 1):] = 0  # the x axis itself and below
    if not major_only:  # a linear axis has no minor ticks; a tick may run on into its blurred label
        return [p for p, _ in _tick_clusters(prof, minlen)]
    prof[prof >= reach - 1] = 0  # label strokes touching the axis, not ticks
    big = prof.max()
    if big < minlen:
        return []
    # major ticks only: minor ticks are shorter, and clustering at the long length keeps them apart
    return [p for p, _ in _tick_clusters(prof, max(minlen, 0.75 * big))]


def _first_run(v):
    n = 0
    for x in v:
        if not x:
            break
        n += 1
    return n


def calibrate(img, xlabels, ylabels, yscale="linear", xpick=None, ypick=None, ymajor=False):
    """Axes from the major ticks matched in order (left to right, bottom to top) to the printed
    labels. xpick/ypick: indices of the found ticks to use, if more ticks than labels are found."""
    # the evenly spaced subset: a marker overlapping an axis can add a stray candidate
    xt = sorted(regular_ticks(ticks(img, "x"), tol=4))
    yt = sorted(regular_ticks(ticks(img, "y", major_only=ymajor or yscale == "log10"), tol=4), reverse=True)  # bottom first
    if xpick is not None:
        xt = [xt[i] for i in xpick]
    if ypick is not None:
        yt = [yt[i] for i in ypick]
    if len(xt) != len(xlabels) or len(yt) != len(ylabels):
        raise ValueError(f"ticks found x={[round(t) for t in xt]} y={[round(t) for t in yt]}; "
                         f"labels x={xlabels} y={ylabels}")
    xa = Axis("linear", list(zip(xt, xlabels)))
    ya = Axis(yscale, list(zip(yt, ylabels)))
    return xa, ya


# --------------------------------------------------------------------------- colour

def colour_mask(img, rgb, tol=90, strength=0.35, cos_min=0.95):
    """Ink of this colour, including pale anti-aliased strokes: the pixel's departure from white
    points the way the colour's does (cosine >= cos_min) and is at least `strength` of it."""
    ink = 255.0 - img.astype(float)
    ref = 255.0 - np.array(rgb, float)
    n = np.linalg.norm(ref)
    proj = ink @ (ref / n)
    mag = np.linalg.norm(ink, axis=2) + 1e-9
    return (proj / mag >= cos_min) & (proj >= strength * n)


# --------------------------------------------------------------------------- markers

def _shape(shape, s):
    """Boolean masks (outline, inside) of a marker shape of outer width s px."""
    n = int(s) + 2
    yy, xx = np.mgrid[0:n, 0:n] - (n - 1) / 2
    w = max(4.0, s * 0.1)
    if shape == "circle":
        d = np.hypot(xx, yy)
    elif shape == "square":
        d = np.maximum(abs(xx), abs(yy))
    else:  # diamond
        d = (abs(xx) + abs(yy)) / 1.25
    R = s / 2
    return (d <= R) & (d >= R - w), d < R - w - 2


def _rings(m, shape, size):
    """Open markers by template matching: ink on the outline and paper inside. Peaks (col, row, score)."""
    from scipy.signal import fftconvolve
    mf = m.astype(float)
    best = None
    for s in (size * 0.9, size, size * 1.1):
        ring, inside = _shape(shape, s)
        a = fftconvolve(mf, ring[::-1, ::-1] / ring.sum(), mode="same")
        b = fftconvolve(mf, inside[::-1, ::-1] / inside.sum(), mode="same")
        # outline inked; inside mostly paper (a fit line may cross it; a filled or half-filled marker may not)
        sc = np.where(b < 0.4, a, 0.0)
        best = sc if best is None else np.maximum(best, sc)
    mx = ndimage.maximum_filter(best, size=int(size * 0.6))
    pk = np.argwhere((best == mx) & (best > 0.6))
    return [(c + 0.5, r + 0.5, float(best[r, c])) for r, c in pk]


def markers(img, rgb, kind, size, tol=90, shape="circle"):
    """Centres (col, row, score) of markers of one colour. kind 'open': an outline of the colour
    with paper inside (template matching); 'filled': solid ink of the colour at least size/2 across.
    size: marker width in px."""
    m = colour_mask(img, rgb, tol)
    if kind == "open":
        return _rings(m, shape, size)
    k = max(3, int(size * 0.45))
    core = ndimage.binary_opening(m, structure=np.ones((k, k), bool))
    lab, n = ndimage.label(core)
    out = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        if len(rr) < 0.15 * size * size:
            continue
        out.append((cc.mean() + 0.5, rr.mean() + 0.5, len(rr), rr.min(), rr.max() + 1))
    return out


def read_markers_at(img, xa, ya, rgb, kind, size, at, window_px=None, tol=90, note="", shape="circle"):
    """For each x position in `at`, the marker of this colour and kind nearest to it in x
    (within window_px). Interval: the marker centre +- 0.15 marker plus calibration misfit."""
    found = markers(img, rgb, kind, size, tol, shape)
    if kind == "open":  # (col, row, score): no extent
        found = [(c, r, s, None, None) for c, r, s in found]
    areas = sorted(f[2] for f in found)
    typical = areas[len(areas) // 2] if areas else 0
    win = window_px if window_px is not None else size
    out = []
    used = set()
    mis = max(xa.residual_px, ya.residual_px)
    for x in at:
        pc = xa.to_pixel(x)
        cand = [(abs(f[0] - pc), f) for f in found if abs(f[0] - pc) <= win and (f[0], f[1]) not in used]
        if not cand:
            out.append({"x": x, "y": None, "note": f"no {kind} marker within {win} px of x (hidden or absent)"})
            continue
        # the marker nearest x; a half-filled marker of another series, or one partly hidden,
        # has a smaller solid core and is refused below
        cand.sort(key=lambda t: t[0])
        c, r, a, r0, r1 = cand[0][1]
        if kind == "filled" and a < 0.75 * typical:
            out.append({"x": x, "y": None, "note": f"only a partial filled marker near x ({a} px against a typical "
                        f"{typical}): hidden behind another, or a half-filled marker of another series"})
            continue
        used.add((c, r))
        h = size * 0.15 + mis + 1
        lo_px, hi_px, how = r - h, r + h, f"{kind} marker, score/area {a:.3g}"
        if kind == "filled" and a > 1.6 * typical:
            # two markers of this colour merged: the value lies somewhere in the merged blob
            lo_px, hi_px = r0 + size * 0.35, r1 - size * 0.35
            lo_px, hi_px = min(lo_px, r - h), max(hi_px, r + h)
            how = f"filled marker merged with another ({a} px against a typical {typical}): interval spans both"
        y, ylo, yhi = ya.to_value(r), ya.to_value(hi_px), ya.to_value(lo_px)
        out.append({"x": round(xa.to_value(c), 3), "y": y, "lo": min(ylo, yhi), "hi": max(ylo, yhi),
                    "px": [c, r], "px_lo": lo_px, "px_hi": hi_px, "note": (note + " " + how).strip()})
    return out


# --------------------------------------------------------------------------- dashed lines

def read_dashed(img, xa, ya, rgb, at, size, half_window=None, tol=90, exclude_rgbs=()):
    """A dashed straight fit line of one colour (straight in axis units: on a log axis a straight
    line in pixels too). Markers (blobs wider than the dash stroke in both directions) are removed;
    the remaining thin strokes within half_window px of x are fitted by a line in pixels."""
    m = colour_mask(img, rgb, tol)
    k = max(3, int(size * 0.45))
    blobs = ndimage.binary_dilation(ndimage.binary_opening(ndimage.binary_fill_holes(m), structure=np.ones((k, k), bool)),
                                    iterations=int(size * 0.3))
    strokes = m & ~blobs
    lab, n = ndimage.label(strokes)
    sizes = ndimage.sum(strokes, lab, range(1, n + 1))
    keep = np.zeros(n + 1, bool)
    keep[1:] = sizes >= 15
    strokes = keep[lab]
    # centre of each stroke run per column, inside the plot (right of the y axis, above the x axis)
    xr, xh, yc, yh = axis_lines(img)
    pts = []
    for c in range(int(yc + yh + 2), strokes.shape[1]):
        for s, e in _runs(strokes[: int(xr - xh - 1), c]):
            if e - s <= size * 0.4:
                pts.append((c + 0.5, (s + e) / 2))
    pts = np.array(pts)
    if len(pts) < 30:
        return [{"x": x, "y": None, "note": "too few dash pixels"} for x in at]
    # the one straight line through most dashes (RANSAC, fixed seed), refined by least squares
    rng = np.random.default_rng(0)
    best = None
    for _ in range(400):
        i, j = rng.choice(len(pts), 2, replace=False)
        if abs(pts[i, 0] - pts[j, 0]) < size:
            continue
        sl = (pts[j, 1] - pts[i, 1]) / (pts[j, 0] - pts[i, 0])
        res = pts[:, 1] - (pts[i, 1] + sl * (pts[:, 0] - pts[i, 0]))
        n = int((np.abs(res) < 5).sum())
        if best is None or n > best[0]:
            best = (n, np.abs(res) < 5)
    inl = pts[best[1]]
    p = np.polyfit(inl[:, 0], inl[:, 1], 1)
    res = inl[:, 1] - np.polyval(p, inl[:, 0])
    c0, c1 = inl[:, 0].min(), inl[:, 0].max()
    out = []
    for x in at:
        pc = xa.to_pixel(x)
        if pc < c0 - size or pc > c1 + size:
            out.append({"x": x, "y": None, "note": "outside the drawn line"})
            continue
        row = float(np.polyval(p, pc))
        h = 2 * float(np.std(res)) + max(xa.residual_px, ya.residual_px) + 1.5
        y, ylo, yhi = ya.to_value(row), ya.to_value(row + h), ya.to_value(row - h)
        out.append({"x": x, "y": y, "lo": min(ylo, yhi), "hi": max(ylo, yhi), "px": [pc, row],
                    "px_lo": row - h, "px_hi": row + h,
                    "note": f"straight line through {len(inl)} dash columns, {c0:.0f}-{c1:.0f} px"})
    return out


COLOURS = {"red": (248, 40, 8), "blue": (8, 56, 248), "green": (8, 216, 40),
           "purple": (188, 88, 188), "cyan": (60, 184, 232), "grey": (150, 150, 150),
           "orange": (248, 140, 20), "magenta": (230, 60, 230)}


def line_panel(image, at, xlabels, ylabels, colour, yscale="linear", size=70, ymajor=False, **kw):
    xa, ya = calibrate(image, xlabels, ylabels, yscale, ymajor=ymajor)
    return read_dashed(image, xa, ya, COLOURS[colour], [float(a) for a in at], size, **kw)


def marker_panel(image, at, xlabels, ylabels, colour, kind, yscale="linear", size=70, ymajor=False, **kw):
    xa, ya = calibrate(image, xlabels, ylabels, yscale, ymajor=ymajor)
    return read_markers_at(image, xa, ya, COLOURS[colour], kind, size, [float(a) for a in at], **kw)


# --------------------------------------------------------------------------- error bars

def error_bar(img, rgb, c, r, size, ya, tol=90):
    """Ends of the vertical error bar through the marker at (c, r): follow ink of the colour
    up and down the marker's centre column (+-2 px) beyond the marker. Returns (row_top, row_bottom)
    or None for an end hidden inside the marker."""
    m = colour_mask(img, rgb, tol)
    cols = slice(int(c) - 2, int(c) + 3)
    col = m[:, cols].any(axis=1)
    half = int(size * 0.55)
    top = bot = None
    rr = int(r) - half
    gap = 0
    last = None
    while rr > 0:
        if col[rr]:
            last, gap = rr, 0
        else:
            gap += 1
            if gap > 4:
                break
        rr -= 1
    top = last
    rr, gap, last = int(r) + half, 0, None
    while rr < m.shape[0] - 1:
        if col[rr]:
            last, gap = rr, 0
        else:
            gap += 1
            if gap > 4:
                break
        rr += 1
    bot = last
    return top, bot
