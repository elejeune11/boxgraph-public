"""Shared reading code for the measured plots of chen2012 (Figs. 2-5, S1-S3, S5, 6 H): open markers
with error bars, and bars with error bars. Builds on _c12 (axes, colour masks, ring templates).

Calibration: the major ticks found on each axis (_c12.ticks) plus the other axis line itself (a tick at
an axis origin merges with the axis line and is not found as a tick), reduced to the evenly spaced subset,
matched in order to the printed labels (left to right, bottom to top). The misfit is the largest distance
in pixels between a tick and the fitted line; it is added to every interval.

Markers: open markers of one colour, found by template matching of their outline (_c12._rings) in the
colour's ink, kept only if the outline is closed in at least 6 of 8 sectors (error-bar caps and crossing
lines are not), and the strongest of any within 1.3 marker widths of each other (a cap with its stem
and a connecting line can make a weaker square-like peak next to a real marker). Value: the marker
centre; interval +-(0.15 marker + misfit + 1 px).

Error bars (error_bar_caps): from the marker centre, walk up and down its centre column (+-2 px) over ink
of the colour, and over ink of other series that may cover the stem, until 4 rows of bare paper. The end
is the centre row of the farthest cap reached: rows where the horizontal run of the colour through the
column is 0.35-1.5 marker wide and reaches 0.15 marker to each side of it, beyond the marker's own outline (cap_from px from the
centre: half + 6 for squares, whose flat edge would pass for a cap; half + 4 for diamonds, where the
connecting lines meet the vertices; half - 4 for circles, whose outline near its top is narrower than a
cap). Without a cap, that end lies inside the marker and is taken as at most the marker's own extent
(`half` px, measured on the image for each series). Each end gets +-(cap half-thickness ~ 5 px + misfit)
as its outer bound. The overlay draws the error bar's span (px_lo-px_hi) through each cross, so the bar ends
that were read can be checked; where no bar was found, the value's interval is drawn.
"""

from __future__ import annotations

import os
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12  # noqa: E402
from boxgraph.digitize import Axis, regular_ticks  # noqa: E402


def calibrate(img, xlabels, ylabels, yscale="linear", ymajor=False, xpick=None, ypick=None, xscale="linear",
              add_origin=(True, True), tick_minlen=10):
    xr, xh, yc, yh = _c12.axis_lines(img)
    xc = list(_c12.ticks(img, "x", minlen=tick_minlen, major_only=xscale == "log10"))
    yc_ = list(_c12.ticks(img, "y", minlen=tick_minlen, major_only=ymajor or yscale == "log10"))
    if add_origin[0]:
        xc.append(yc)
    if add_origin[1]:
        yc_.append(xr)
    xt = sorted(regular_ticks(_dedupe(xc), tol=4))
    yt = sorted(regular_ticks(_dedupe(yc_), tol=4), reverse=True)
    if xpick is not None:
        xt = [xt[i] for i in xpick]
    if ypick is not None:
        yt = [yt[i] for i in ypick]
    if len(xt) != len(xlabels) or len(yt) != len(ylabels):
        raise ValueError(f"ticks x={[round(t) for t in xt]} y={[round(t) for t in yt]}; labels {xlabels} {ylabels}")
    return Axis(xscale, list(zip(xt, xlabels))), Axis(yscale, list(zip(yt, ylabels)))


def _dedupe(c, d=8):
    out = []
    for v in sorted(c):
        if out and v - out[-1] < d:
            out[-1] = (out[-1] + v) / 2
        else:
            out.append(v)
    return out


def grey_mask(img, lo=100, hi=200, sat=30):
    """Mid-grey ink: neither black text nor white paper, and colourless."""
    f = img.astype(float)
    m = f.mean(axis=2)
    s = f.max(axis=2) - f.min(axis=2)
    return (m >= lo) & (m <= hi) & (s <= sat)


def mask_of(img, colour, tol=90):
    if colour == "grey":
        return grey_mask(img)
    rgb = _c12.COLOURS[colour] if isinstance(colour, str) else colour
    return _c12.colour_mask(img, rgb, tol)


def _run_through(row, c, slack=3):
    hit = [k for k in range(int(c) - slack, int(c) + slack + 1) if 0 <= k < len(row) and row[k]]
    if not hit:
        return None
    lo = hi = hit[len(hit) // 2]
    while lo > 0 and row[lo - 1]:
        lo -= 1
    while hi < len(row) - 1 and row[hi + 1]:
        hi += 1
    return lo, hi


def error_bar_caps(m, c, r, cap_from, size, paper=None, half=0):
    """Rows (top, bottom) of the caps closing the error bar through the marker at (c, r); None where no cap.
    Walk outward from the marker centre along column c (+-2 px), through the marker (`half` px) and then over
    ink of the colour or of another series, stopping at 4 rows of bare paper. A cap is a run of rows, at least cap_from px from the centre, where the
    horizontal run of the colour through c is 0.35-1.5 marker wide and reaches at least 0.15 marker to each
    side of c (one side of a cap may be hidden behind another series);
    the end is the centre row of the farthest cap reached."""
    cs = slice(int(c) - 2, int(c) + 3)
    col = m[:, cs].any(axis=1)
    other = (~paper[:, cs]).any(axis=1) if paper is not None else np.zeros_like(col)
    H = len(col)
    out = []
    for step in (-1, 1):
        rr, bare = int(r), 0
        caps = []
        while 0 <= rr < H:
            if col[rr]:
                bare = 0
                if abs(rr - r) >= cap_from:
                    run = _run_through(m[rr], c)
                    if run and 0.35 * size <= run[1] - run[0] + 1 <= 1.5 * size \
                            and min(c - run[0], run[1] - c) >= 0.15 * size:
                        caps.append(rr)
            elif other[rr] or abs(rr - r) <= half:
                bare = 0
            else:
                bare += 1
                if bare > 3:
                    break
            rr += step
        if not caps:
            out.append(None)
            continue
        # the farthest contiguous group of cap rows
        far = caps[-1]
        grp = [far]
        for k in reversed(caps[:-1]):
            if abs(k - grp[-1]) <= 2:
                grp.append(k)
            else:
                break
        out.append(float(np.mean(grp)))
    return tuple(out)


def _shape(shape, s):
    """Outline and inside masks of a marker of outer width s px: as _c12._shape, plus triangles pointing up
    ('tri_up') or down ('tri_down'), measured from their centroid."""
    if shape not in ("tri_up", "tri_down"):
        return _c12._shape(shape, s)
    n = int(s) + 2
    yy, xx = np.mgrid[0:n, 0:n] - (n - 1) / 2
    if shape == "tri_down":
        yy = -yy
    R = s / 2
    d = np.maximum(2 * yy, np.sqrt(3) * np.abs(xx) - yy)
    w = max(4.0, s * 0.1)
    return (d <= R) & (d >= R - w), d < R - w - 2


def _closed(m, c, r, shape, size):
    """Number of the outline's 8 angular sectors (of 45 degrees) with less than half their outline inked.
    A real marker is closed all round (a sector or two may be hidden by another series); an error bar's
    stem and caps, or crossing lines, leave most sectors open."""
    ring, _ = _shape(shape, size)
    n = ring.shape[0]
    r0, c0 = int(round(r - (n - 1) / 2)), int(round(c - (n - 1) / 2))
    if r0 < 0 or c0 < 0 or r0 + n > m.shape[0] or c0 + n > m.shape[1]:
        return 8
    win = m[r0:r0 + n, c0:c0 + n]
    yy, xx = np.mgrid[0:n, 0:n] - (n - 1) / 2
    sector = ((np.arctan2(yy, xx) + np.pi) / (np.pi / 4)).astype(int) % 8
    bad = 0
    for k in range(8):
        sel = ring & (sector == k)
        if sel.sum() and win[sel].mean() < 0.5:
            bad += 1
    return bad


def _rings(m, shape, size, inside_max=0.4):
    """As _c12._rings, with the largest inked share of the marker's inside as a parameter (a thick
    connecting line drawn through an open marker inks more of it)."""
    from scipy.signal import fftconvolve
    mf = m.astype(float)
    best = None
    for s in (size * 0.9, size, size * 1.1):
        ring, inside = _shape(shape, s)
        a = fftconvolve(mf, ring[::-1, ::-1] / ring.sum(), mode="same")
        b = fftconvolve(mf, inside[::-1, ::-1] / inside.sum(), mode="same")
        sc = np.where(b < inside_max, a, 0.0)
        best = sc if best is None else np.maximum(best, sc)
    mx = ndimage.maximum_filter(best, size=int(size * 0.6))
    pk = np.argwhere((best == mx) & (best > 0.6))
    return [(c + 0.5, r + 0.5, float(best[r, c])) for r, c in pk]


def find_markers(img, colour, shape, size, tol=90, box=None, min_score=0.6, sep=1.0, max_open=2, inside_max=0.4):
    """Peaks of the outline template, strongest first; a weaker peak within sep * size of a stronger one is
    a cap, a crossing line or a corner of the same marker, and is dropped; so is a peak whose outline is
    open in more than max_open of 8 sectors (_closed)."""
    m = mask_of(img, colour, tol)
    if box is not None:
        keep = np.zeros_like(m)
        c0, r0, c1, r1 = box
        keep[r0:r1, c0:c1] = True
        m = m & keep
    pk = _rings(m, shape, size, inside_max)
    pk = [p for p in pk if p[2] >= min_score and _closed(m, p[0], p[1], shape, size) <= max_open]
    pk.sort(key=lambda p: -p[2])
    kept = []
    for p in pk:
        if all(np.hypot(p[0] - q[0], p[1] - q[1]) > size * sep for q in kept):
            kept.append(p)
    return m, sorted(kept)


def points(img, xa, ya, colour, shape, size, half=None, tol=90, box=None, bars=True, min_score=0.6,
           xmin=None, xmax=None, note="", sep=1.3, max_open=2, cap_from=None, ymax=None, inside_max=0.4,
           exclude=None):
    """Every open marker of this colour and shape, left to right, with its error bar."""
    m, pk = find_markers(img, colour, shape, size, tol, box, min_score, sep, max_open, inside_max)
    half = half if half is not None else size / 2
    mis = max(xa.residual_px, ya.residual_px, 0.5)
    if cap_from is None:
        cap_from = {"square": half + 6, "diamond": half + 4}.get(shape, half - 4)
    paper = img.astype(float).min(axis=2) > 200
    out = []
    for c, r, s in pk:
        # a triangle is placed by its bounding box centre, a quarter of its radius from the centroid found
        r = r + {"tri_down": size / 8, "tri_up": -size / 8}.get(shape, 0.0)
        x = xa.to_value(c)
        if (xmin is not None and x < xmin) or (xmax is not None and x > xmax):
            continue
        if ymax is not None and ya.to_value(r) > ymax:  # the legend's sample marker, above the data
            continue
        if exclude and exclude[0] <= x <= exclude[1] and exclude[2] <= ya.to_value(r) <= exclude[3]:
            continue  # the legend's box inside the plot (x0, x1, y0, y1 in axis units)
        h = size * 0.15 + mis + 1
        y = ya.to_value(r)
        a, b = ya.to_value(r + h), ya.to_value(r - h)
        d = {"x": round(x, 3), "y": y, "lo": min(a, b), "hi": max(a, b), "px": [c, r],
             "px_lo": r - h, "px_hi": r + h, "note": (note + f" {shape} marker, score {s:.2f}").strip()}
        if bars:
            top, bot = error_bar_caps(m, c, r, cap_from, size, paper=paper, half=half)
            e = 5 + mis
            notes = []
            if top is None:
                top_row, top_out = r - half, r - half - e
                notes.append("upper")
            else:
                top_row, top_out = top, top - e
            if bot is None:
                bot_row, bot_out = r + half, r + half + e
                notes.append("lower")
            else:
                bot_row, bot_out = bot, bot + e
            d["bar_hi"], d["bar_lo"] = ya.to_value(top_row), ya.to_value(bot_row)
            d["bar_hi_outer"], d["bar_lo_outer"] = ya.to_value(top_out), ya.to_value(bot_out)
            if d["bar_lo"] > d["bar_hi"]:
                for k1, k2 in (("bar_lo", "bar_hi"), ("bar_lo_outer", "bar_hi_outer")):
                    d[k1], d[k2] = d[k2], d[k1]
            d["px_lo"], d["px_hi"] = float(top_row), float(bot_row)
            if notes:
                d["note"] += f"; error bar ({' and '.join(notes)} end) not seen outside the marker: taken as at " \
                             f"most the marker's extent"
        out.append(d)
    return out


def panel(image, at, xlabels, ylabels, colour, shape, size, yscale="linear", ymajor=False, xpick=None, ypick=None,
          xscale="linear", add_origin=(True, True), match_tol=None, tick_minlen=10, **kw):
    """Calibrate, read every marker; with `at`, keep the one nearest each printed x."""
    xa, ya = calibrate(image, xlabels, ylabels, yscale, ymajor, xpick, ypick, xscale, add_origin, tick_minlen)
    rd = points(image, xa, ya, colour, shape, size, **kw)
    cal = f"x ticks {[round(p) for p, _ in xa.marks]} = {xlabels}, y ticks {[round(p) for p, _ in ya.marks]} = " \
          f"{ylabels}; misfit {xa.residual_px:.1f}/{ya.residual_px:.1f} px"
    for r in rd:
        r["note"] += "; " + cal
    if at:
        return with_x(rd, [float(a) for a in at], match_tol if match_tol is not None else 1.0)
    return rd


# --------------------------------------------------------------------------- bar charts

def _long_rows(d, frac=0.6):
    """Rows where a dark run spans at least frac of the width (frame lines, axes)."""
    out = []
    for r in range(d.shape[0]):
        runs = _c12._runs(d[r])
        if runs and max(e - s for s, e in runs) >= frac * d.shape[1]:
            out.append(r)
    return out


def bars(image, at, ylabels, bar_w, yscale="linear", ymajor=False, ypick=None, dark_thr=128, standing=0.0,
         first=None, mirror_only=False, note="", debug=False, xlabels=None, x_origin=False, ink="dark",
         rotate=False, tick_minlen=10):
    """Bars of a bar chart, left to right, numbered 1, 2, ... (x is the bar's index; `at` picks indices).
    With `xlabels` (a histogram), x is the bin centre on the calibrated x axis (its major ticks, plus the
    y axis line if x_origin), and every bin is returned. ink="nonwhite" takes any non-white ink (coloured
    bars and outlines) instead of dark ink. rotate=True reads a histogram drawn sideways (bars growing
    leftward from an axis on the right): the crop is turned a quarter clockwise first, and each reading's
    pixel position is turned back onto the crop.

    Calibration: the y axis's major ticks (plus the x axis line), matched to `ylabels` from the bottom.
    Bars: dark ink (grey < dark_thr) connected to the x axis line (legend boxes and labels, which float,
    are dropped). In each column inside the plot, the first dark row below the top of the
    plot (below a frame's top line, if the plot is framed) is that column's top. Columns with one top (within
    4 px) form segments; a segment at least half a bar wide (optionally with edge columns inked down to the
    axis for at least `standing` of the way) is a bar top. Segments of equal top split by narrow taller
    runs (the error bar's cap and stem) are joined; a segment two or more bars wide (adjacent bars of equal
    height) is split evenly. The value is the top edge's stroke centre.
    Error bar: from the bar's top edge up the column of its stem (the centre of the highest narrow run joined
    across; +-4 px), while ink continues (grey < 190, as thin stems are drawn lighter; gaps of 2 px bridged)
    and up to the first cap (a horizontal run at least 4 strokes or 0.15 bar wide; a label touching the cap
    beyond it is not followed); the upper end is the centre of the cap's
    stroke. A bar with no narrow taller run has no error bar visible above it. The lower end is read inside an open (white) bar the same
    way; inside a filled or hatched bar it is hidden and is taken as the mirror of the upper end.
    Intervals: value +-(stroke/2 + 1 px + misfit); bar ends +-(stroke + misfit)."""
    H0 = image.shape[0]
    img = np.ascontiguousarray(np.rot90(image, k=-1)) if rotate else image
    g = img.astype(float)[..., :3].mean(axis=2)
    d = g < dark_thr if ink == "dark" else img.astype(float)[..., :3].min(axis=2) < 170
    xr, xh, yc, yh = _c12.axis_lines(img)
    xa = None
    if xlabels is not None:
        xc_ = list(_c12.ticks(img, "x")) + ([yc] if x_origin else [])
        xt = sorted(regular_ticks(_dedupe(xc_), tol=4))
        if len(xt) != len(xlabels):
            raise ValueError(f"x ticks {[round(t) for t in xt]} for labels {xlabels}")
        xa = Axis("linear", list(zip(xt, xlabels)))
    yc_ = list(_c12.ticks(img, "y", minlen=tick_minlen, major_only=ymajor or yscale == "log10")) + [xr]
    yt = sorted(regular_ticks(_dedupe(yc_), tol=4), reverse=True)
    if ypick is not None:
        yt = [yt[i] for i in ypick]
    if len(yt) != len(ylabels):
        raise ValueError(f"y ticks {[round(t) for t in yt]} for labels {ylabels}")
    ya = Axis(yscale, list(zip(yt, ylabels)))
    mis = max(ya.residual_px, 0.5)
    base = int(xr - xh - 1)
    c0 = int(yc + yh + 3)
    W = d.shape[1]
    # keep only ink connected to the axes (bars stand on the x axis; legend boxes, labels and brackets float)
    lab, _ = ndimage.label(d, structure=np.ones((3, 3), bool))
    keep = set(np.unique(lab[int(xr), int(yc) + 5:])) - {0}
    d = np.isin(lab, list(keep))
    # lighter ink (thin stems), also only where connected to the axes (brackets and labels float)
    light = (g < 190) if ink == "dark" else (img.astype(float)[..., :3].min(axis=2) < 190)
    lab2, _ = ndimage.label(light, structure=np.ones((3, 3), bool))
    light = np.isin(lab2, list(set(np.unique(lab2[int(xr), int(yc) + 5:])) - {0}))
    top0 = 0
    longs = [r for r in _long_rows(d[:base - 3, int(yc + yh + 2):]) if r < base / 2]
    if longs:  # a frame's top line
        top0 = max(longs) + 3
    tops = np.full(W, -1)
    for c in range(c0, W):
        col = d[top0:base, c]
        nz = np.nonzero(col)[0]
        if len(nz):
            tops[c] = top0 + nz[0]
    # stroke width of the bars' top edges: the commonest short dark run starting at a top
    strokes = []
    for c in range(c0, W):
        if tops[c] >= 0:
            n = 0
            while tops[c] + n < base and d[tops[c] + n, c]:
                n += 1
            if n < 20:
                strokes.append(n)
    lw = float(np.median(strokes)) if strokes else 4.0
    segs = []
    c = c0
    while c < W:
        if tops[c] < 0:
            c += 1
            continue
        s = c
        while c + 1 < W and tops[c + 1] >= 0 and abs(tops[c + 1] - tops[c]) <= 4:
            c += 1
        segs.append([s, c, float(np.median(tops[s:c + 1]))])
        c += 1
    if debug:
        print("raw", [(s, e, t) for s, e, t in segs if e - s > 5])
    # join equal tops across a narrow interruption (cap, stem)
    # the bars' own tops: a grey closing of the top profile removes runs narrower than half a bar that stand
    # above it (an error bar's stem and cap, or a label touching them) and keeps the steps between bars
    big = float(base)
    prof = np.where(tops >= 0, tops, big).astype(float)
    k = max(3, int(0.5 * bar_w))
    closed = ndimage.minimum_filter1d(ndimage.maximum_filter1d(prof, k), k)
    joined = []  # [start, end, top, stems]: stems are the narrow taller runs over the bar
    c = c0
    while c < W:
        if closed[c] >= big - 1:
            c += 1
            continue
        s = c
        while c + 1 < W and closed[c + 1] < big - 1 and abs(closed[c + 1] - closed[s]) <= 4:
            c += 1
        t = float(np.median(closed[s:c + 1]))
        over = [cc for cc in range(s, c + 1) if prof[cc] < t - 2]
        stems = []
        for a, b in _c12._runs(np.isin(np.arange(s, c + 1), over)):
            stems.append((s + a, s + b - 1, float(prof[s + a:s + b].min())))
        joined.append([s, c, t, stems])
        c += 1
    if debug:
        print("joined", [tuple(j[:3]) for j in joined])
    found = []
    for s, e, t, stems in joined:
        w = e - s + 1
        if w < 0.5 * bar_w:
            continue
        # standing on the axis: the edge columns are inked down to the axis
        edge = []
        for cc in (s, e):
            cols = d[int(t):base, max(0, cc - 7):cc + 8]
            edge.append(cols.any(axis=1).mean())
        if debug:
            print("segment", s, e, t, stems, [round(v, 2) for v in edge])
        if min(edge) < standing:
            continue
        n = max(1, int(round(w / bar_w)))
        for k in range(n):
            a, b = s + k * w / n, s + (k + 1) * w / n - 1
            mine = [st for st in stems if a <= (st[0] + st[1]) / 2 <= b]
            mid = (a + b) / 2  # the run nearest the bar's centre (a neighbour's edge may intrude at the sides)
            best = min(mine, key=lambda st: abs((st[0] + st[1]) / 2 - mid)) if mine else None
            stem = (best[0] + best[1]) / 2 if best else None
            found.append((a, b, t, stem))
    if first is not None:
        found = found[first:]
    out = []
    if xa is not None:  # a histogram: every bin, at its centre
        picks = [(round(xa.to_value((s + e) / 2), 4), k) for k, (s, e, _, _) in enumerate(found)]
    else:
        picks = [(float(a), int(round(float(a))) - 1) for a in at]
    for idx, k in picks:
        if not 0 <= k < len(found):
            out.append({"x": idx, "y": None, "note": f"only {len(found)} bars found"})
            continue
        s, e, t, stem = found[k]
        cc = int(round(stem if stem is not None else (s + e) / 2))
        ry = t + lw / 2
        h = lw / 2 + 1 + mis
        y = ya.to_value(ry)
        a_, b_ = ya.to_value(ry + h), ya.to_value(ry - h)
        rd = {"x": idx, "y": y, "lo": min(a_, b_), "hi": max(a_, b_), "px": [cc, ry], "px_lo": ry - h,
              "px_hi": ry + h}
        # error bar, upper end: up the centre column (+-1) from the top edge
        col = light[:, cc - 4:cc + 5].any(axis=1)  # thin stems are drawn lighter than the bars
        r, gap, last = int(t) - 1, 0, None
        cap_rows = []
        while r > top0:
            if col[r]:
                last, gap = r, 0
                run = _run_through(light[r], cc, slack=4) if r < t - lw - 2 else None
                if run and run[1] - run[0] + 1 >= max(4 * lw, 0.15 * bar_w):
                    cap_rows.append(r)  # the cap: a horizontal run across the stem
                elif cap_rows:
                    break  # past the cap: a label touching it is not the error bar
            else:
                gap += 1
                if gap > 2:
                    break
            r -= 1
        if cap_rows:
            last = int(round(np.mean(cap_rows) - lw / 2))  # so that last + lw/2 is the cap's centre
        notes = [note] if note else []
        if xa is not None:
            pass  # a histogram's bins carry no error bars
        elif last is None or last > t - lw - 2:
            notes.append("no error bar above the bar")
        else:
            up = last + lw / 2
            # lower end: inside an open bar, the stem continues below the top edge
            inner = d[int(t + lw + 3):base - 3, int(s + 0.25 * (e - s))].mean() if base - 3 > t + lw + 3 else 1
            lo_row = None
            if inner < 0.1 and not mirror_only:
                # the stem is drawn from the top edge down; it ends where paper begins
                r2 = int(t + lw)
                while r2 < base and col[r2]:
                    r2 += 1
                if r2 - (t + lw) > 2 and r2 < base - 3:
                    lo_row = r2 - lw / 2
            if lo_row is None:
                lo_row = 2 * ry - up
                notes.append("lower end hidden in the bar: taken as the mirror of the upper")
            e_ = lw + mis
            rd["bar_hi"], rd["bar_lo"] = ya.to_value(up), ya.to_value(lo_row)
            rd["bar_hi_outer"], rd["bar_lo_outer"] = ya.to_value(up - e_), ya.to_value(lo_row + e_)
            rd["px_lo"], rd["px_hi"] = up, lo_row
        cal = f"y ticks {[round(p) for p in yt]} = {ylabels}, misfit {ya.residual_px:.1f} px"
        if xa is not None:
            cal += f"; x ticks {[round(p) for p, _ in xa.marks]} = {xlabels}, misfit {xa.residual_px:.1f} px"
        rd["note"] = "; ".join(notes + [f"bar columns {s:.0f}-{e:.0f}, top row {t:.0f}, stroke {lw:.0f} px; " + cal])
        if rotate:  # back onto the crop as rendered: rotated (row i, col j) is crop (row H0-1-j, col i)
            c_, r_ = rd["px"]
            rd["px"] = [r_, H0 - 1 - c_]
            rd.pop("px_lo", None)
            rd.pop("px_hi", None)
        out.append(rd)
    return out


def with_x(readings, at, tol):
    """Match readings to printed x positions (nearest within tol, in axis units), keeping x as printed."""
    out = []
    for x in at:
        cand = [r for r in readings if abs(r["x"] - x) <= tol]
        if not cand:
            out.append({"x": x, "y": None, "note": f"no marker within {tol} of x"})
            continue
        r = dict(min(cand, key=lambda r: abs(r["x"] - x)))
        r["note"] += f"; marker centre at x = {r['x']:.2f}"
        r["x"] = x
        out.append(r)
    return out
