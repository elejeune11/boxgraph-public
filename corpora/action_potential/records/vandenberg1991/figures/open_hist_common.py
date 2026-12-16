"""Shared reading code for the open-bar histograms with a predicted curve (Fig. 5, p. 10).

Everything is taken from the image:
- the y axis is the leftmost long vertical line, the baseline the lowest long horizontal line;
- y ticks are the marks left of the y axis, x ticks the marks below the baseline. The longer
  ones are the labelled (major) ticks; the lowest y major is 0 (on the baseline), the first x
  major is 0 (on the y axis), and each next major adds the printed step;
- bars are open rectangles side by side: their vertical edges stand on the baseline, and the
  bin width and phase are fitted to the tall edges; each bin's value is the centre of its top
  edge, a horizontal line joined to both side edges;
- the predicted curve is traced from its start at the y axis with the bar edges removed.
The step arguments are the value between neighbouring tick marks (labelled or not).
"""
import importlib.util
import os

import numpy as np


def dark(image):
    g = image.astype(float).mean(axis=2)
    paper = float(np.percentile(g, 60))
    ink = float(np.percentile(g, 0.5))
    return g < (paper + ink) / 2


def runs(flags):
    out, start = [], None
    for i, f in enumerate(list(flags) + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            out.append((start, i))
            start = None
    return out


def longest(v, gap=3):
    best, start, last = (0, 0, 0), None, None
    for i, x in enumerate(list(v) + [False] * (gap + 1)):
        if x:
            if start is None:
                start = i
            last = i
        elif start is not None and i - last > gap:
            if last + 1 - start > best[0]:
                best = (last + 1 - start, start, last + 1)
            start = None
    return best


def axes(m):
    H, W = m.shape
    colrun = [longest(m[:, c]) for c in range(W)]
    tall = max(r[0] for r in colrun)
    # y axis: the leftmost column whose run is at least 0.6 of the tallest (a bar edge is shorter
    # than the axis only for low bars; the first bar's edge may be as tall, but it is right of it)
    cands = [c for c in range(W) if colrun[c][0] >= 0.6 * tall]
    c = cands[0]
    cols = [c]
    while cols[-1] + 1 < W and colrun[cols[-1] + 1][0] >= 0.6 * tall:
        cols.append(cols[-1] + 1)
    # the axis line is about as thick as the bar lines; keep the first group only
    rowrun = [longest(m[r, c:]) for r in range(H)]
    wide = max(r[0] for r in rowrun)
    rows = [r for r in range(H) if rowrun[r][0] >= 0.7 * wide]
    rb = max(rows)
    # the baseline: the rows of that long line contiguous with the lowest one (a low curve or
    # bar tops just above it are separated from it by shorter rows)
    base = [rb]
    while base[-1] - 1 in rows:
        base.append(base[-1] - 1)
    x_end = c + max(rowrun[r][2] for r in base)
    return (min(cols), max(cols)), (min(base), max(base)), x_end, colrun[c]


def tick_groups(lengths, cap):
    pos = sorted(p for p, n in lengths.items() if 4 <= n <= cap)
    groups, cur = [], []
    for p in pos + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= 20:
                groups.append(((cur[0] + cur[-1]) / 2.0, max(lengths[q] for q in cur)))
            cur = []
        if p is not None:
            cur.append(p)
    return groups


def calibrate(positions, values):
    p = np.polyfit(positions, values, 1)
    mis_val = float(np.max(np.abs(np.polyval(p, positions) - values))) if len(positions) > 2 else 0.0
    return p, mis_val


def y_calibration(m, ycols, base, ystep, top_row):
    c0 = ycols[0]
    lengths = {}
    for r in range(top_row, base[1] + 3):
        n = 0
        while c0 - 1 - n >= 0 and m[r, c0 - 1 - n]:
            n += 1
        lengths[r] = n
    g = [x for x in tick_groups(lengths, 80) if x[0] < base[0] - 10 and x[1] >= 6]
    # the baseline is y = 0 (labelled 0.0 beside it); every tick above it (labelled or not) adds
    # the tick step; a tick hidden under a bar or the curve is skipped by rounding
    zero = (base[0] + base[1]) / 2.0
    major = [zero] + sorted([r for r, n in g], reverse=True)
    d = -np.diff(major)
    sp = float(np.median(d[d < 1.5 * d.min()]))
    vals = [round((zero - r) / sp) * ystep for r in major]
    p, mis = calibrate(np.array(major), np.array(vals))
    return p, mis, major, vals


def x_calibration(m, ycols, base, x_end, xstep):
    r1 = base[1]
    lengths = {}
    for c in range(ycols[0] - 3, min(x_end + 10, m.shape[1])):
        n = 0
        while r1 + 1 + n < m.shape[0] and m[r1 + 1 + n, c]:
            n += 1
        lengths[c] = n
    g = [x for x in tick_groups(lengths, 60) if x[0] > ycols[1] + 5 and x[1] >= 6]
    # the y axis stands at x = 0 (labelled 0 under it); every tick right of it adds the tick step
    zero = (ycols[0] + ycols[1]) / 2.0
    major = [zero] + sorted([c for c, n in g])
    d = np.diff(major)
    sp = float(np.median(d[d < 1.5 * d.min()]))
    vals = [round((c - zero) / sp) * xstep for c in major]
    p, mis = calibrate(np.array(major), np.array(vals))
    return p, mis, major, vals


def edges(m, ycols, base, x_end, thick):
    """Vertical bar edges standing on the baseline: (centre column, height in px)."""
    r0 = base[0]
    up = {}
    for c in range(ycols[1] + 1, x_end):
        n, r, gap = 0, r0 - 1, 0
        while r >= 0 and gap <= 2:
            if m[r, c]:
                n += 1 + gap
                gap = 0
            else:
                gap += 1
            r -= 1
        up[c] = n
    flags = [up.get(c, 0) >= 3 * thick for c in range(x_end)]
    out = []
    for a, b in runs(flags):
        if b - a <= 3 * thick:
            out.append(((a + b - 1) / 2.0, max(up[c] for c in range(a, b))))
    return out, up


def bin_grid(edge_cols, y_axis_col):
    """Fit edge = e0 + k w (k integer) to the edge columns. The y axis is the left edge of
    the first bar when no edge is found between it and the next."""
    cs = sorted([y_axis_col] + [c for c, _ in edge_cols])
    d = np.diff(cs)
    w = float(np.median(d[d > 0.5 * np.median(d)]))
    ks = np.round((np.array(cs) - cs[0]) / w)
    p = np.polyfit(ks, cs, 1)
    return float(p[1]), float(p[0]), float(np.max(np.abs(np.polyval(p, ks) - cs)))


def bar_top(m, a, b, r0, thick):
    """Top edge of the bar between edge columns a and b: the highest block of rows dark
    across >= 75% of the interior with both side edges dark from there to the baseline.
    Returns (top_row, bottom_row) of that block, or None when only the baseline is there."""
    ia, ib = int(round(a + thick)), int(round(b - thick))
    if ib - ia < 3:
        ia, ib = int(round(a + 0.5 * thick)), int(round(b - 0.5 * thick))
    inner = m[:, ia:ib + 1]
    full = inner.mean(axis=1) >= 0.75
    la, lb = int(round(a - thick)), int(round(a + thick))
    ra, rb = int(round(b - thick)), int(round(b + thick))
    left = m[:, max(la, 0):lb + 1].any(axis=1)
    right = m[:, ra:rb + 1].any(axis=1)
    blocks = runs(full[: r0])
    for s, e in blocks:
        if e >= r0 - 1:
            return None
        if left[s:r0].mean() > 0.85 and right[s:r0].mean() > 0.85:
            return s, e - 1
    return None


def read_bars(image, ystep, xstep):
    m = dark(image)
    ycols, base, x_end, yrun = axes(m)
    thick = base[1] - base[0] + 1
    yp, ymis, ymaj, yvals = y_calibration(m, ycols, base, ystep, max(yrun[1] - 5, 0))
    xp, xmis, xmaj, xvals = x_calibration(m, ycols, base, x_end, xstep)
    ed, _ = edges(m, ycols, base, x_end, thick)
    e0, w, emis = bin_grid([e for e in ed if e[0] > ycols[1] + thick], (ycols[0] + ycols[1]) / 2.0)
    r0 = base[0]
    zero_row = float(np.polyval(np.polyfit(yvals, ymaj, 1), 0.0))
    out = []
    tops = []
    k = 0
    while e0 + (k + 1) * w <= x_end + 0.5 * w:
        a, b = e0 + k * w, e0 + (k + 1) * w
        if b > x_end + thick:
            break
        xc = float(np.polyval(xp, (a + b) / 2.0))
        top = bar_top(m, a, b, r0, thick)
        tops.append((a, b, top))
        if top is None:
            hi = float(np.polyval(yp, r0 - 2 * thick) - np.polyval(yp, zero_row))
            out.append({"x": xc, "y": 0.0, "lo": 0.0, "hi": hi, "px": [(a + b) / 2.0, (base[0] + base[1]) / 2.0],
                        "note": f"bin {k}: no top edge above the baseline line; a bar no taller than two line "
                                f"widths at most (the interval)"})
        else:
            s, e = top
            row = (s + e) / 2.0
            y = float(np.polyval(yp, row) - np.polyval(yp, zero_row))
            merged = (e - s + 1) > 1.6 * thick
            half = (e - s + 1) / 2.0 if merged else thick / 2.0 + 1.0
            dy = abs(yp[0]) * half + ymis
            note = (f"bin {k}: top edge rows {s}-{e}" + (" (merged with the curve; interval the whole block)" if merged else "")
                    + f"; y calibration misfit {ymis:.4f}, bin grid misfit {emis:.1f} px")
            out.append({"x": xc, "y": y, "lo": max(y - dy, 0.0), "hi": y + dy, "px": [(a + b) / 2.0, row],
                        "px_lo": row - half, "px_hi": row + half, "note": note})
        k += 1
    info = {"m": m, "ycols": ycols, "base": base, "x_end": x_end, "thick": thick, "yp": yp, "ymis": ymis,
            "xp": xp, "xmis": xmis, "e0": e0, "w": w, "zero_row": zero_row, "edges": ed, "tops": tops}
    return out, info


_tspec = importlib.util.spec_from_file_location("trace_dp", os.path.join(os.path.dirname(__file__), "trace_dp.py"))
tdp = importlib.util.module_from_spec(_tspec)
_tspec.loader.exec_module(tdp)


def read_curve(image, at, ystep, xstep, debug=None):
    """The predicted curve: the smoothest falling path (trace_dp) from the top of the first
    column right of the y axis, through the image with the bar edges, the y axis and the
    baseline removed. Where the curve runs along a bar top the two make one run; the reading's
    interval is then the whole run."""
    _, info = read_bars(image, ystep, xstep)
    m = info["m"].copy()
    thick, base, ycols = info["thick"], info["base"], info["ycols"]
    e0, w, x_end = info["e0"], info["w"], info["x_end"]
    k = 0
    while e0 + k * w <= x_end + 1:
        c = e0 + k * w
        m[:, max(int(c - thick), 0): int(c + thick) + 1] = False
        k += 1
    m[:, : ycols[1] + int(thick) + 1] = False
    m[base[0] - int(thick):, :] = False
    H, W = m.shape
    start = ycols[1] + int(thick) + 2
    c = start
    while c < W and not m[:, c].any():
        c += 1
    seed_row = float(np.nonzero(m[:, c])[0].min())
    path = tdp.smooth_path(m, c, min(x_end, W), seed_row, max_gap=int(2 * thick + 6), monotone=True,
                           max_half=0.2 * base[0])
    if debug is not None:
        debug.update(path)
    cols = np.array(sorted(path))
    yp, ymis, zero_row, xp = info["yp"], info["ymis"], info["zero_row"], info["xp"]
    inv = np.polyfit(np.polyval(xp, np.arange(W)), np.arange(W), 1)
    out = []
    for xv in at:
        cx = float(np.polyval(inv, xv))
        ci = int(round(cx))
        if ci in path:
            row, half = path[ci][0], max(path[ci][1], thick / 2.0) + 1.0
            note = f"on the traced path; interval the dark run in this column ({2 * path[ci][1]:.0f} px) plus 1 px"
        else:
            left = cols[cols < cx]
            right = cols[cols > cx]
            if len(left) == 0 or len(right) == 0:
                out.append({"x": float(xv), "y": None, "note": "outside the traced path"})
                continue
            cl, cr = left[-1], right[0]
            rl, rr = path[cl][0], path[cr][0]
            row = rl + (rr - rl) * (cx - cl) / (cr - cl)
            half = max(path[cl][1], path[cr][1], thick / 2.0) + 1.0 + abs(rr - rl) / 2.0
            note = f"between path columns {cl} and {cr} (a removed bar edge), interpolated"
        y = float(np.polyval(yp, row) - np.polyval(yp, zero_row))
        dy = abs(yp[0]) * half + ymis
        out.append({"x": float(xv), "y": y, "lo": y - dy, "hi": y + dy, "px": [cx, row],
                    "px_lo": row - half, "px_hi": row + half, "note": note})
    return out


