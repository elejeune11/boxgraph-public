"""Shared reading code for the raster violin and scatter plots of adebowale2021.

Each reading file names one panel and the printed tick labels it matched, and
calls a function here.  Everything else comes from the image:

  y axis    the tick marks left of the y spine (dark runs reaching left from the
            spine, `_common.left_ticks`); the longest ones are the labelled ticks
            and are matched top to bottom to the printed labels the reading file
            gives (the only values typed in from the paper).  A linear fit of row
            against value is the calibration; its misfit (at least half a pixel)
            enters every interval.
  categories the tick marks hanging below the x axis (`_common.category_ticks`),
            numbered 0, 1, ... from the left.
  violin    (violin plots with a dashed median line) in a band of columns around
  medians   each category, a "dash" is a horizontal run (8-90 px) of dark grey
            pixels that is thin: the pixels 9 rows above and below are not dark,
            so the vertical sides of a black violin and its tails fail.  A row
            belongs to the median line when it has at least two dashes, roughly
            centred on the category; the rows that do form one thin band (at most
            16 rows).  The value is the darkness-weighted centre row of that band
            over the dash columns, and the 95% interval is half the band's
            thickness at half-darkness plus the calibration misfit.  A category with
            more than one band, or none, is left out of the reading.
  scatter   (scatter plots with a solid median line) in the band, a row belongs to
  medians   the median line when its longest run of dark pixels (of the line's
            colour, or dark grey) is at least `min_w` px, roughly centred on the
            category and not crossing the band edge (the significance bars and
            spines do).  The value and interval are as for violin medians.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402
from boxgraph import digitize as dg  # noqa: E402


def gray_dark(img, level=130, sat=45):
    f = img.astype(float)
    return (f.max(axis=2) < level) & ((f.max(axis=2) - f.min(axis=2)) < sat)


def darkness(img, ink="gray"):
    f = img.astype(float)
    if ink == "any":
        return np.clip(255.0 - f.min(axis=2), 0, None)
    grey = (f.max(axis=2) - f.min(axis=2)) < 45
    return np.where(grey, 255.0 - f.max(axis=2), 0.0)


def left_ticks(img, fa, max_len=160):
    """Tick marks left of a thick y spine: (row centre, length).  The spine's outer
    edge is the median, over the box rows, of where the dark run left of the box
    ends (most rows have no tick there); a tick is a dark run of 3 or more px
    reaching left from that edge."""
    d = C.dark_mask(img, level=120)
    c0, r0, r1 = int(fa.box[0]), int(fa.box[1]), int(fa.box[3])
    edges = []
    for r in range(r0, r1):
        c = c0 - 1
        while c > 0 and d[r, c] and c0 - c < 60:
            c -= 1
        edges.append(c)
    edge = int(np.median(edges))
    lens = {}
    for r in range(max(0, r0 - 8), min(d.shape[0], r1 + 8)):
        n = 0
        while n < max_len and edge - n >= 0 and d[r, edge - n]:
            n += 1
        if 3 <= n < max_len:
            lens[r] = n
    groups = dg._runs(np.array(sorted(lens))) if lens else []
    return [((s + e + 1) / 2, max(lens[r] for r in range(s, e + 1))) for s, e in groups]


def y_axis(img, ylabels, frac=0.8):
    """Box and linear (or log10) y axis from the left tick marks; `ylabels` top to bottom."""
    fa = dg.find_axes(img)
    # a box without a right spine: find_axes can take a tall violin tail for it; the
    # box then ends where the x spine does
    g = gray_dark(img, level=170)
    ra = int(round(fa.box[3]))
    ends = [dg._longest_run(g[r, int(fa.box[0]) - 2:], gap=60) for r in range(ra - 2, min(ra + 8, g.shape[0]))]
    ln, a, b = max(ends)
    xend = int(fa.box[0]) - 2 + b - 1
    if xend > fa.box[2] + 20:
        fa.box = (fa.box[0], fa.box[1], float(xend), fa.box[3])
    if len(fa.y_ticks) == len(ylabels):          # thin spines: find_axes sees the ticks
        return fa, sorted(fa.y_ticks)
    ticks = left_ticks(img, fa)
    if not ticks:
        raise dg.CalibrationError("no tick marks left of the y spine")
    longest = max(n for _, n in ticks)
    major = sorted(p for p, n in ticks if n >= frac * longest)
    if len(major) != len(ylabels):
        raise dg.CalibrationError(f"found {len(major)} labelled y ticks, expected {len(ylabels)}: {major}")
    return fa, major


def category_ticks(img, fa, min_len=6):
    """Short tick marks hanging below the x spine: column centres.  The spine's lower
    edge is the last row (below the box) where most of the box width is dark."""
    g = gray_dark(img)
    c0, r0, c1, r1 = (int(round(v)) for v in fa.box)
    bottom = r1
    for r in range(r1, min(r1 + 60, g.shape[0])):
        if g[r, c0 + 10:c1 - 10].mean() > 0.5:
            bottom = r
    start = bottom + 1
    cols = []
    for c in range(c0 + 40, c1 - 40):              # away from the side spines, which run on below the axis
        st = start
        while st < min(start + 6, g.shape[0] - 1) and not g[st, c]:   # a ragged spine edge
            st += 1
        n = 0
        while st + n < g.shape[0] and g[st + n, c]:
            n += 1
        if min_len <= n <= 200:
            cols.append(c)
    runs = dg._runs(np.array(cols)) if cols else []
    return [(s + e + 1) / 2 for s, e in runs if e - s + 1 <= 60]


def categories(img, fa, ncat, low_frac=0.15):
    """Category centres: the tick marks below the x spine when there are `ncat` of
    them; otherwise (panels drawn without ticks, or with ticks hidden) the centres
    of the `ncat` groups of inked columns inside the box, below the significance
    bars (the violins and point clouds themselves), split at gaps of 15 px or more
    (counted above the lowest 15% of the box, where wide violin bottoms can touch)."""
    cats = category_ticks(img, fa)
    if ncat is None or len(cats) == ncat:
        return cats, "ticks"
    f = img.astype(float)
    ink = f.min(axis=2) < 200
    c0, r0, c1, r1 = (int(round(v)) for v in fa.box)
    top = sig_bars_bottom(gray_dark(img), fa, (c1 - c0) / (ncat + 1))
    low = int(r1 - low_frac * (r1 - r0))             # above the wide bottoms, which can touch
    proj = ink[top:low, c0 + 8:c1 - 8].sum(axis=0)
    cols = np.nonzero(proj >= 3)[0]
    groups = []
    for s, e in (dg._runs(cols) if len(cols) else []):
        groups.append([s, e])
    merged = []
    for s, e in groups:
        if merged and s - merged[-1][1] < 15:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    merged = [(s, e) for s, e in merged if e - s >= 20]
    if len(merged) != ncat:
        raise dg.CalibrationError(f"found {len(cats)} category ticks and {len(merged)} inked column groups, "
                                  f"expected {ncat}")
    return [c0 + 8 + (s + e + 1) / 2 for s, e in merged], "inked column groups"


def sig_bars_bottom(g, fa, spacing):
    """First row below the lowest significance bar (a dark run at least 0.6 category
    spacings long in the upper 60% of the box); the asterisks above it are not data."""
    c0, r0, c1, r1 = (int(round(v)) for v in fa.box)
    last = r0
    for r in range(r0 + 6, int(r0 + 0.6 * (r1 - r0))):
        ln, _, _ = dg._longest_run(g[r, c0 + 6:c1 - 6], gap=1)
        if ln >= 0.6 * spacing:
            last = r
    return last + 6


def _axis(major, ylabels, scale):
    return dg.Axis(scale, [(p, float(v)) for p, v in zip(major, ylabels)])


def _band_value(img, rows, cols_by_row, yax, ink="gray"):
    """Darkness-weighted centre of a thin horizontal line over the given columns."""
    dk = darkness(img, ink)
    r0, r1 = min(rows) - 8, max(rows) + 9
    cols = sorted({c for cs in cols_by_row.values() for c in cs})
    prof = dk[r0:r1][:, cols].mean(axis=1)
    prof = prof - prof.min()
    w = prof / prof.sum()
    row = r0 + float((w * np.arange(r1 - r0)).sum()) + 0.5
    half_max = np.nonzero(prof >= 0.5 * prof.max())[0]
    thick = half_max.max() - half_max.min() + 1
    half = thick / 2 + C._misfit(yax)
    y, lo, hi = C._interval(yax, row, half)
    return row, thick, y, lo, hi


def violin_medians(img, ylabels, yscale="linear", ncat=None, band_frac=0.45, min_dashes=2, max_gap=30):
    fa, major = y_axis(img, ylabels)
    yax = _axis(major, ylabels, yscale)
    cats, how = categories(img, fa, ncat)
    spacing = min(np.diff(cats)) if len(cats) > 1 else 300
    half = band_frac * spacing
    g = gray_dark(img)
    H = g.shape[0]
    thin = g.copy()
    thin[9:] &= ~g[:-9]
    thin[:-9] &= ~g[9:]
    c0, r0b, c1, r1b = fa.box
    top = sig_bars_bottom(g, fa, spacing)
    out = []
    for k, xc in enumerate(cats):
        lo_c, hi_c = int(round(xc - half)), int(round(xc + half))
        good = {}
        for r in range(max(int(r0b) + 4, top), min(int(r1b) - 4, H - 10)):
            runs = dg._runs(np.nonzero(thin[r, lo_c:hi_c])[0])
            dashes = [(a + lo_c, b + lo_c) for a, b in runs if 8 <= b - a + 1 <= 90]
            # the dashes of one line: the longest chain with gaps of at most max_gap px
            # (the two sides of a black violin's outline are further apart)
            chains, cur = [], []
            for d in dashes:
                if cur and d[0] - cur[-1][1] > max_gap:
                    chains.append(cur)
                    cur = []
                cur.append(d)
            if cur:
                chains.append(cur)
            dashes = max(chains, key=len) if chains else []
            if len(dashes) < min_dashes:
                continue
            mid = (dashes[0][0] + dashes[-1][1]) / 2
            if abs(mid - xc) > 0.35 * half:
                continue
            good[r] = [c for a, b in dashes for c in range(a, b + 1)]
        bands = dg._runs(np.array(sorted(good))) if good else []
        bands = [(s, e) for s, e in bands if e - s + 1 <= 16]
        if len(bands) != 1:
            out.append({"x": k, "y": None, "note": f"category {k}: {len(bands)} candidate median lines {bands}"})
            continue
        s, e = bands[0]
        sub = {r: good[r] for r in range(s, e + 1)}
        row, thick, y, lo, hi = _band_value(img, list(sub), sub, yax)
        cols = sorted({c for cs in sub.values() for c in cs})
        out.append({"x": k, "y": y, "lo": lo, "hi": hi, "px": [float(xc), float(row)],
                    "px_lo": float(row - thick / 2), "px_hi": float(row + thick / 2),
                    "note": f"dashed median, rows {s}-{e}, columns {cols[0]}-{cols[-1]}, {thick} px at half darkness; "
                            f"y misfit {yax.residual_px:.2f} px; categories from {how}"})
    return [r for r in out if r.get("y") is not None]   # unread categories are left out (see figures.md)


def scatter_medians(img, ylabels, yscale="linear", ncat=None, band_frac=0.45, min_w=None, color=None, tol=90,
                    centre_tol=0.3, contiguous=False):
    """`contiguous`: the line must be one unbroken run of at least min_w px (for black
    open markers, whose rows are broken by their holes)."""
    fa, major = y_axis(img, ylabels)
    yax = _axis(major, ylabels, yscale)
    cats, how = categories(img, fa, ncat, low_frac=0.0)
    spacing = min(np.diff(cats)) if len(cats) > 1 else 300
    half = band_frac * spacing
    mw = min_w if min_w is not None else 0.5 * half
    colors = color if isinstance(color, list) else [color] * len(cats)   # one line colour per category
    masks = [gray_dark(img) if c is None else (dg.color_mask(img, c, tol) | gray_dark(img)) for c in colors]
    c0, r0b, c1, r1b = fa.box
    top = sig_bars_bottom(gray_dark(img), fa, spacing)
    out = []
    for k, xc in enumerate(cats):
        lo_c, hi_c = int(round(xc - half)), int(round(xc + half))
        m = masks[k]
        good = {}
        for r in range(max(int(r0b) + 4, top), int(r1b) - 4):
            cols = np.nonzero(m[r, lo_c:hi_c])[0]     # markers can hide parts of the line
            if len(cols) < max(25, 0.4 * mw):
                continue
            if contiguous:
                ln, a0, b0 = dg._longest_run(m[r, lo_c:hi_c], gap=1)
                if ln < mw:
                    continue
                cols = np.arange(a0, b0)
            a, b = cols.min() + lo_c, cols.max() + lo_c
            if b - a + 1 < mw:
                continue
            if a <= lo_c + 2 or b >= hi_c - 3:
                continue
            if abs((a + b) / 2 - xc) > centre_tol * half:
                continue
            good[r] = list(range(a, b + 1))
        bands = dg._runs(np.array(sorted(good))) if good else []
        bands = [(s, e) for s, e in bands if 2 <= e - s + 1 <= 40]   # taller bands are marker clusters
        if len(bands) != 1:
            out.append({"x": k, "y": None, "note": f"category {k}: {len(bands)} candidate median lines {bands}"})
            continue
        s, e = bands[0]
        sub = {r: good[r] for r in range(s, e + 1)}
        row, thick, y, lo, hi = _band_value(img, list(sub), sub, yax, "gray" if colors[k] is None else "any")
        out.append({"x": k, "y": y, "lo": lo, "hi": hi, "px": [float(xc), float(row)],
                    "px_lo": float(row - thick / 2), "px_hi": float(row + thick / 2),
                    "note": f"median line rows {s}-{e}, {thick} px at half darkness; y misfit {yax.residual_px:.2f} px; "
                            f"categories from {how}"})
    return [r for r in out if r.get("y") is not None]   # unread categories are left out (see figures.md)
