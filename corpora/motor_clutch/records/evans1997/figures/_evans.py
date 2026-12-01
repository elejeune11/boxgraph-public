"""Shared reading code for the line panels of evans1997 (Figs. 6, 7, 8: scanned, black on white).

Each reading file names one panel's printed tick labels, a seed point on one curve, and
the x positions to read, and calls `read_curve`. Stubs pin this file by SHA-256.

Everything is found in the image:
  box     the plot frame: the longest dark vertical runs in the left and right parts of the
          crop and the longest dark horizontal runs in its upper and lower parts.
  ticks   the panels have inward tick marks: short dark strokes rising from the bottom line
          (running right from the left line). Major ticks are the longest; they are matched
          in pixel order to the printed labels the stub gives (the only paper values used),
          choosing the subset with the smallest misfit of a straight line when more strokes
          are found than labels. The largest residual (at least half a pixel) is the misfit.
  curve   dark pixels inside the frame. The curve is followed column by column from the seed:
          in each column the dark runs no thicker than `max_run` px are candidates, and the
          one nearest the position extrapolated from the last traced columns is kept if it is
          within `max_jump` px. Columns where only thick runs are found (an open symbol's side
          drawn across the line) are bridged. A value at x is the median of the traced centres
          within +-`win` px of its column, after a local straight-line fit.

Intervals (95%): half the line thickness, the y misfit, one pixel, the scatter of the traced
centres about the local fit, and the local slope times the x misfit.
"""
from itertools import combinations

import numpy as np


def dark(img, thr=128):
    return img.astype(float).mean(axis=2) < thr


def _groups(idx, gap=1):
    idx = np.asarray(sorted(idx))
    if len(idx) == 0:
        return []
    cut = np.where(np.diff(idx) > gap)[0] + 1
    return [g for g in np.split(idx, cut) if len(g)]


def _longest_run(v, gap=2):
    on = np.where(v)[0]
    best = (0, 0, 0)
    for g in _groups(on, gap):
        n = int(g[-1] - g[0] + 1)
        if n > best[0]:
            best = (n, int(g[0]), int(g[-1]))
    return best


def frame(m):
    """Columns of the left and right lines, rows of the top and bottom lines (inner edges)."""
    H, W = m.shape
    col_len = np.array([_longest_run(m[:, c])[0] for c in range(W)])
    row_len = np.array([_longest_run(m[r, :])[0] for r in range(H)])

    def line(lens, lo, hi):
        seg = lens[lo:hi]
        top = seg.max()
        idx = np.where(seg >= 0.8 * top)[0] + lo
        g = max(_groups(idx), key=lambda g: lens[g].sum())
        return int(g[0]), int(g[-1])

    left = line(col_len, 0, W // 2)
    right = line(col_len, W // 2, W)
    top = line(row_len, 0, H // 2)
    bottom = line(row_len, H // 2, H)
    return {"left": left, "right": right, "top": top, "bottom": bottom}


def tick_strokes(m, fr, which, lo, hi):
    """Positions of inward strokes of length lo..hi px from the bottom (x) or left (y) line.
    On the x axis a stroke may also run outward below the bottom line (Fig. 8A draws the tick at
    0 that way, its inward part hidden under filled symbols); the two are pooled."""
    if which == "x":
        pos = _strokes(m, fr, "x", lo, hi) + _strokes(m, fr, "x_out", lo, hi)
        pooled = []
        for p in sorted(pos):
            if pooled and p - pooled[-1][-1] <= 6:
                pooled[-1].append(p)
            else:
                pooled.append([p])
        return [float(np.mean(g)) for g in pooled]
    return _strokes(m, fr, "y", lo, hi)


def _strokes(m, fr, which, lo, hi):
    out = {}
    if which in ("x", "x_out"):
        r0 = fr["bottom"][0] - 1 if which == "x" else fr["bottom"][1] + 1
        step = -1 if which == "x" else 1
        for c in range(fr["left"][1] + 20, fr["right"][0] - 20):
            n, r = 0, r0
            while 0 <= r < m.shape[0] and m[r, c] and n <= hi + 1:
                n += 1
                r += step
            if n > hi and 12 <= c < fr["right"][0] - 20:
                # a tick running on into filled symbols: its length is taken as the part that is
                # a thin isolated stroke (nothing dark 12 px either side)
                k, q = 0, r0
                while k < hi and m[q, c] and not (m[q, c - 12] or m[q, c + 12]):
                    k += 1
                    q += step
                n = k
            out[c] = n
    else:
        c0 = fr["left"][1] + 1
        for r in range(fr["top"][1] + 4, fr["bottom"][0] - 3):
            n, c = 0, c0
            while c < m.shape[1] and m[r, c] and n <= hi + 1:
                n += 1
                c += 1
            out[r] = n
    good = [p for p, n in out.items() if lo <= n <= hi]
    res = []
    for g in _groups(good):
        if len(g) > 20:
            continue
        res.append(((g[0] + g[-1]) / 2.0 + 0.5, max(out[p] for p in g)))
    if not res:
        return []
    L = max(n for _, n in res)
    return [p for p, n in res if n >= 0.7 * L]


def fit_axis(pix, labels):
    vals = np.array(labels, float)
    pix = sorted(pix)
    n = len(vals)
    if len(pix) < n:
        raise ValueError(f"found {len(pix)} ticks for {n} labels")
    best = None
    for sub in combinations(pix, n):
        p = np.array(sub)
        b, a = np.polyfit(vals, p, 1)
        res = float(np.max(np.abs(p - (a + b * vals))))
        if best is None or res < best[0]:
            best = (res, a, b, list(p))
    res, a, b, used = best
    return {"a": a, "b": b, "misfit": max(res, 0.5), "marks": used}


def to_px(ax, v):
    return ax["a"] + ax["b"] * v


def to_val(ax, p):
    return float((p - ax["a"]) / ax["b"])


def calibrate(img, spec):
    m = dark(img, spec.get("thr", 128))
    fr = frame(m)
    lo, hi = spec.get("tick_len", (20, 70))
    xa = fit_axis(tick_strokes(m, fr, "x", lo, hi) + spec.get("x_extra", []), spec["x"])
    ya = fit_axis(tick_strokes(m, fr, "y", lo, hi) + spec.get("y_extra", []), spec["y"])
    return m, fr, xa, ya


def _runs(col):
    return [(g[0], g[-1] + 1) for g in _groups(np.where(col)[0])]


def trace(m, fr, seed, spec):
    pad = spec.get("inset", 12)
    c_lo, c_hi = fr["left"][1] + pad, fr["right"][0] - pad
    r_lo, r_hi = fr["top"][1] + pad, fr["bottom"][0] - pad
    c_lo = max(c_lo, int(spec.get("c_min", c_lo)))
    c_hi = min(c_hi, int(spec.get("c_max", c_hi)))
    max_run, max_jump = spec.get("max_run", 14), spec.get("max_jump", 10)
    blank = spec.get("blank", [])

    def cands(c):
        out = []
        for a, b in _runs(m[r_lo:r_hi, c]):
            a, b = a + r_lo, b + r_lo
            if any(x0 <= c < x1 and y0 <= (a + b) / 2 < y1 for x0, y0, x1, y1 in blank):
                continue
            if b - a <= max_run:
                out.append(((a + b) / 2.0, b - a))
        return out

    start = int(seed[0])
    cs = cands(start)
    if not cs:
        return {}
    first = min(cs, key=lambda t: abs(t[0] - seed[1]))
    if abs(first[0] - seed[1]) > 3 * max_jump:
        return {}
    out = {start: first}
    for d in (1, -1):
        hist = [(start, first[0])]
        c, miss = start + d, 0
        while c_lo <= c < c_hi and miss <= spec.get("max_miss", 60):
            k = hist[-spec.get("k", 12):]
            if len(k) >= 3:
                xs, ys = np.array([h[0] for h in k], float), np.array([h[1] for h in k], float)
                s, i0 = np.polyfit(xs, ys, 1)
                pred = s * c + i0
            else:
                pred = hist[-1][1]
            cs = cands(c)
            best = min(cs, key=lambda t: abs(t[0] - pred)) if cs else None
            if best is not None and abs(best[0] - pred) <= max_jump + 0.5 * miss:
                out[c] = best
                hist.append((c, best[0]))
                miss = 0
            else:
                miss += 1
            c += d
    return out


def read_swapped(image, at, spec):
    """A near-vertical stretch of curve, read the other way round: `at` are values on the
    VERTICAL axis, and each reading gives the value on the horizontal axis where the curve
    crosses that level (returned as x = the vertical value, y = the horizontal value). The curve
    is followed row by row (the same tracing on the transposed image; dashes are bridged), and at
    each level the column is taken from a straight-line fit of the traced centres within +-`win`
    rows. Interval: half the line's horizontal width, the x misfit, one pixel and the scatter,
    plus the local d(column)/d(row) times the y misfit."""
    m, fr, xa, ya = calibrate(image, spec)
    frt = {"left": fr["top"], "right": fr["bottom"], "top": fr["left"], "bottom": fr["right"]}
    st = dict(spec)
    st["c_min"], st["c_max"] = spec.get("r_min", 0), spec.get("r_max", 10 ** 6)
    tr = trace(m.T, frt, (spec["seed"][1], spec["seed"][0]), st)   # row -> (column centre, width)
    if not tr:
        return [{"x": float(v), "y": None, "note": "curve not found at the seed"} for v in at]
    thick = float(np.median([L for _, L in tr.values()]))
    rows = np.array(sorted(tr), float) + 0.5
    cols = np.array([tr[int(r - 0.5)][0] for r in rows])
    win = spec.get("win", 15)
    out = []
    for v in at:
        row = float(to_px(ya, float(v)))
        sel = np.abs(rows - row) <= win
        if sel.sum() < 4 or rows[sel].min() > row or rows[sel].max() < row:
            out.append({"x": float(v), "y": None,
                        "note": f"curve traced in {int(sel.sum())} rows within {win} px, not on both sides of this level"})
            continue
        s, i0 = np.polyfit(rows[sel], cols[sel], 1)            # column = s * row + i0
        col = float(s * row + i0)
        scat = float(np.max(np.abs(cols[sel] - (s * rows[sel] + i0))))
        half = 0.5 * thick + xa["misfit"] + 1.0 + scat + abs(s) * ya["misfit"]
        y = to_val(xa, col)
        a1, a2 = to_val(xa, col - half), to_val(xa, col + half)
        out.append({"x": float(v), "y": y, "lo": min(a1, a2), "hi": max(a1, a2), "px": [col, row],
                    "note": f"read across: horizontal value where the curve crosses this level; line {thick:.0f} px wide, "
                            f"{int(sel.sum())} rows, scatter {scat:.1f} px, d(col)/d(row) {s:.2f}; "
                            f"x misfit {xa['misfit']:.1f} px, y misfit {ya['misfit']:.1f} px"})
    return out


def read_curve(image, at, spec):
    if spec.get("swapped"):
        return read_swapped(image, at, spec)
    m, fr, xa, ya = calibrate(image, spec)
    seed = spec["seed"]
    tr = trace(m, fr, seed, spec)
    if not tr:
        return [{"x": float(x), "y": None, "note": "curve not found at the seed"} for x in at]
    thick = float(np.median([L for _, L in tr.values()]))
    win = spec.get("win", 15)
    out = []
    for x in at:
        col = float(to_px(xa, float(x)))
        near = sorted(c for c in tr if abs(c + 0.5 - col) <= win)
        if len(near) < max(3, win // 2):
            out.append({"x": float(x), "y": None,
                        "note": f"curve traced in only {len(near)} columns within {win} px of this x"})
            continue
        xs = np.array(near, float) + 0.5
        ys = np.array([tr[c][0] for c in near])
        s, i0 = np.polyfit(xs, ys, 1)
        cen = float(s * col + i0)
        scat = float(np.max(np.abs(ys - (s * xs + i0))))
        half = 0.5 * thick + ya["misfit"] + 1.0 + scat + min(abs(s), 20.0) * xa["misfit"]
        y = to_val(ya, cen)
        a1, a2 = to_val(ya, cen - half), to_val(ya, cen + half)
        out.append({"x": float(x), "y": y, "lo": min(a1, a2), "hi": max(a1, a2), "px": [col, cen],
                    "px_lo": cen - half, "px_hi": cen + half,
                    "note": f"line {thick:.0f} px; {len(near)} traced columns, scatter {scat:.1f} px, "
                            f"slope {s:.2f}; x misfit {xa['misfit']:.1f} px ({len(xa['marks'])} ticks), "
                            f"y misfit {ya['misfit']:.1f} px ({len(ya['marks'])} ticks)"})
    return out


def describe(image, spec):
    """For writing a stub: the frame, the tick strokes found and the fits."""
    m = dark(image, spec.get("thr", 128))
    fr = frame(m)
    lo, hi = spec.get("tick_len", (20, 70))
    return fr, tick_strokes(m, fr, "x", lo, hi), tick_strokes(m, fr, "y", lo, hi)
