"""Shared reading code for the figures of harland2011 (gnuplot panels, black ink, vector).

Each reading file in this folder names one panel's printed axis labels and one series,
and calls a function here. Everything else comes from the image:

  frame   the plot frame: the columns (rows) whose dark-pixel count is at least 40%
          (60%) of the largest, first and last group; each line's position is the
          centre of its thickness.
  ticks   gnuplot draws major ticks inward on all four sides. Along each axis the
          short dark strokes running in from the frame line (lengths between 0.3% and
          2% of the crop width) are found on both opposite sides and pooled (a curve
          can hide a tick on one side); strokes within 4 px are one tick. They are
          matched, in pixel order, to the printed labels the stub gives (the only
          paper values used); a label printed at the frame itself ('at_left',
          'at_right', 'at_bottom', 'at_top') is placed on that frame line. When there
          are more strokes than labels (a curve or symbol touching the frame) the
          subset with the smallest misfit of a straight line is used; the largest
          residual (at least half a pixel) is the axis misfit.
  units   'scale' ('xscale') multiplies the y (x) label values by the power of ten
          printed in the axis title (e.g. 1e-4 for "k_sf (10^-4 s^-1 um^-2)"), so
          values come out in the plain unit the reading declares.

Series: dark pixels inside the frame, shrunk by the tick length, outside blanked
rectangles given in data coordinates (legends). read_curve, read_ranked and
read_markers say how one series is picked out.

Intervals (95%): half the line thickness, the axis misfit, one pixel of quantisation,
half the jump across a bridged gap, and the local slope times the x misfit.
"""
from itertools import combinations

import numpy as np
from scipy import ndimage, signal
from scipy.spatial import Delaunay


def dark(img, thr=128):
    return img.astype(float).mean(axis=2) < thr


def _groups(idx, gap=1):
    idx = np.asarray(sorted(idx))
    if len(idx) == 0:
        return []
    cut = np.where(np.diff(idx) > gap)[0] + 1
    return [g for g in np.split(idx, cut) if len(g)]


def _longest(v):
    on = np.flatnonzero(v)
    if len(on) == 0:
        return 0
    cut = np.flatnonzero(np.diff(on) > 1)
    starts = np.r_[0, cut + 1]
    ends = np.r_[cut, len(on) - 1]
    return int((on[ends] - on[starts] + 1).max())


def frame(m):
    """(left, right, top, bottom) frame lines, each as (first, last) pixel of its thickness."""
    cc = np.array([_longest(m[:, c]) for c in range(m.shape[1])])
    g = _groups(np.where(cc >= 0.6 * cc.max())[0])
    left, right = (int(g[0][0]), int(g[0][-1])), (int(g[-1][0]), int(g[-1][-1]))
    rr = np.array([_longest(m[r, left[1] + 1:right[0]]) for r in range(m.shape[0])])
    g = _groups(np.where(rr >= 0.6 * rr.max())[0])
    top, bottom = (int(g[0][0]), int(g[0][-1])), (int(g[-1][0]), int(g[-1][-1]))
    return left, right, top, bottom


def _centre(line):
    return (line[0] + line[1] + 1) / 2.0


def _run(m, start, step, fixed, axis, max_len):
    """Length of the dark run starting at `start` and moving by `step` along rows
    (axis=0, fixed column) or columns (axis=1, fixed row)."""
    n, p = 0, start
    lim = m.shape[0] if axis == 0 else m.shape[1]
    while 0 <= p < lim and (m[p, fixed] if axis == 0 else m[fixed, p]) and n <= max_len:
        n += 1
        p += step
    return n


def ticks(m, fr, which):
    left, right, top, bottom = fr
    W = m.shape[1]
    lo, hi = max(int(0.003 * W), 4), int(0.02 * W)
    sides = []
    if which == "x":
        rng = range(left[1] + 3, right[0] - 2)
        sides.append({c: _run(m, bottom[0] - 1, -1, c, 0, hi) for c in rng})
        sides.append({c: _run(m, top[1] + 1, 1, c, 0, hi) for c in rng})
    else:
        rng = range(top[1] + 3, bottom[0] - 2)
        sides.append({r: _run(m, left[1] + 1, 1, r, 1, hi) for r in rng})
        sides.append({r: _run(m, right[0] - 1, -1, r, 1, hi) for r in rng})
    found = []
    for runs in sides:
        good = [p for p, n in runs.items() if lo <= n <= hi]
        for g in _groups(good):
            if len(g) <= 0.01 * W:
                found.append((g[0] + g[-1] + 1) / 2.0)
    pooled = []
    for p in sorted(found):
        if pooled and p - pooled[-1][-1] <= 4:
            pooled[-1].append(p)
        else:
            pooled.append([p])
    return [float(np.mean(g)) for g in pooled]


def _fit(tick_pix, labels, fixed_pix, fixed_val, descending=False):
    """Labels in increasing order are matched to ticks in increasing pixel order (x) or
    decreasing pixel order (y, rows grow downward)."""
    labels = sorted(labels, reverse=descending)
    pix = sorted(tick_pix)
    if len(pix) < len(labels):
        raise ValueError(f"found {len(pix)} ticks for {len(labels)} labels")
    best = None
    for sub in ([pix] if len(pix) == len(labels) else combinations(pix, len(labels))):
        p = np.array(list(sub) + fixed_pix, float)
        v = np.array(labels + fixed_val, float)
        b, a = np.polyfit(v, p, 1)
        res = float(np.max(np.abs(p - (a + b * v))))
        if best is None or res < best[0]:
            best = (res, a, b)
    res, a, b = best
    return {"a": a, "b": b, "misfit": max(res, 0.5), "n": len(labels) + len(fixed_val)}


def calibrate(img, spec):
    m = dark(img)
    fr = frame(m)
    left, right, top, bottom = fr
    sx, sy = spec["x"], spec["y"]
    fxp, fxv, fyp, fyv = [], [], [], []
    for key, line, P, V in (("at_left", left, fxp, fxv), ("at_right", right, fxp, fxv)):
        if sx.get(key) is not None:
            P.append(_centre(line))
            V.append(float(sx[key]))
    for key, line, P, V in (("at_bottom", bottom, fyp, fyv), ("at_top", top, fyp, fyv)):
        if sy.get(key) is not None:
            P.append(_centre(line))
            V.append(float(sy[key]))
    xa = _fit(ticks(m, fr, "x"), list(sx["labels"]), fxp, fxv)
    ya = _fit(ticks(m, fr, "y"), list(sy["labels"]), fyp, fyv, descending=True)
    return {"x": xa, "y": ya, "frame": fr, "mask": m, "tick_len": max(int(0.02 * m.shape[1]), 8)}


def to_px(ax, v):
    return ax["a"] + ax["b"] * v


def to_val(ax, p):
    return (p - ax["a"]) / ax["b"]


def xcol(cal, spec, x):
    """Column of an x position given in the reading's unit."""
    return float(to_px(cal["x"], x / spec.get("xscale", 1.0)))


def interior(cal, spec, inset=None):
    """The dark pixels of the plot area, away from the frame and its ticks, legends blanked."""
    m = cal["mask"]
    left, right, top, bottom = cal["frame"]
    t = cal["tick_len"] + 2 if inset is None else inset
    keep = np.zeros_like(m)
    keep[top[1] + 1 + t:bottom[0] - t, left[1] + 1 + t:right[0] - t] = True
    xa, ya = cal["x"], cal["y"]
    for (x0, x1, y0, y1) in spec.get("blank", []):
        c0, c1 = sorted((to_px(xa, x0), to_px(xa, x1)))
        r0, r1 = sorted((to_px(ya, y0), to_px(ya, y1)))
        keep[max(int(r0), 0):int(r1) + 1, max(int(c0), 0):int(c1) + 1] = False
    return m & keep


def col_runs(m, c):
    return [((g[0] + g[-1] + 1) / 2.0, float(g[-1] + 1 - g[0])) for g in _groups(np.where(m[:, c])[0])]


def _value(cal, x, col, cen, half, note, scale):
    xa, ya = cal["x"], cal["y"]
    y = to_val(ya, cen) * scale
    a1, a2 = to_val(ya, cen - half) * scale, to_val(ya, cen + half) * scale
    return {"x": float(x), "y": float(y), "lo": float(min(a1, a2)), "hi": float(max(a1, a2)),
            "px": [float(col), float(cen)], "px_lo": float(cen - half), "px_hi": float(cen + half),
            "note": note + f"; x misfit {xa['misfit']:.1f} px ({xa['n']} marks), "
                           f"y misfit {ya['misfit']:.1f} px ({ya['n']} marks)"}


def read_curve(img, at, spec):
    """One solid curve, alone in its panel: in each column the dark run inside the frame
    (away from the ticks) is taken. Within a tick length of the frame the whole column
    between the frame lines is searched, and a single run touching neither line is the
    curve (a tick touches its line). If the only run rises from the bottom line, the
    curve touches the line and its centre is half a line thickness below the run's top;
    with no run at all, the curve lies within the bottom line and the reading is the
    line's centre, with the line's whole thickness as its interval."""
    cal = calibrate(img, spec)
    xa, ya = cal["x"], cal["y"]
    m = interior(cal, spec)
    fm = cal["mask"]
    left, right, top, bottom = cal["frame"]
    scale = spec.get("scale", 1.0)
    W = m.shape[1]
    tr = {c: col_runs(m, c)[0] for c in range(W) if m[:, c].any() and len(col_runs(m, c)) == 1}
    thick = float(np.median([L for _, L in tr.values()])) if tr else 2.0
    out = []
    for x in at:
        col = xcol(cal, spec, x)
        ci = int(np.floor(col))
        rs = col_runs(m, ci) if 0 <= ci < W else []
        if len(rs) == 1:
            cen, L = rs[0]
            half = 0.5 * L + ya["misfit"] + 1.0
            ks = [k for k in range(ci - 8, ci + 9) if k in tr]
            if len(ks) > 2:
                ys = np.array([tr[k][0] for k in ks])
                slope = float(np.max(np.abs(np.diff(ys)) / np.diff(np.array(ks, float))))
                half += min(slope, 20.0) * xa["misfit"]
            out.append(_value(cal, x, col, cen, half, f"line {thick:.0f} px, run {L:.0f} px", scale))
            continue
        if len(rs) > 1:
            out.append({"x": float(x), "y": None, "note": f"{len(rs)} dark runs in this column"})
            continue
        # within a tick length of a frame line: the whole column between the lines
        inner = fm.copy()
        inner[:top[1] + 1, :] = False
        inner[bottom[0]:, :] = False
        inner &= interior(cal, spec, inset=0)
        runs = col_runs(inner, ci)
        line_half = 0.5 * (bottom[1] + 1 - bottom[0])
        touching = [rb for rb in runs if rb[0] + 0.5 * rb[1] >= bottom[0] - 0.5]
        touch_top = [rb for rb in runs if rb[0] - 0.5 * rb[1] <= top[1] + 1.5]
        free = [rb for rb in runs if rb not in touching and rb not in touch_top]
        # a run rising from the bottom line no longer than the mirror tick hanging from
        # the top line in this column is that tick
        mirror = _run(fm, top[1] + 1, 1, ci, 0, 4 * cal["tick_len"])
        if touching and mirror and touching[0][1] <= mirror + 2:
            touching = []
            touch_top = []
        if len(free) == 1:
            cen, L = free[0]
            half = 0.5 * L + ya["misfit"] + 1.0
            note = f"curve within a tick length of the frame, run {L:.0f} px" + (
                " (a tick in this column)" if touching or touch_top else "")
        elif touching and not free and not touch_top:
            n = touching[0][1]
            cen = bottom[0] - n + 0.5 * thick
            half = 0.5 * thick + ya["misfit"] + 1.0
            note = f"curve touching the bottom frame line: dark run {n:.0f} px above it, line {thick:.0f} px"
        elif free or touching or touch_top:
            out.append({"x": float(x), "y": None,
                        "note": f"{len(runs)} dark runs near the frame, the curve not told from a tick"})
            continue
        else:
            cen = _centre(bottom)
            half = line_half + 0.5 * thick + ya["misfit"] + 1.0
            note = ("no curve above the bottom frame line here: the curve lies within the line "
                    f"({bottom[1] + 1 - bottom[0]} px thick)")
        out.append(_value(cal, x, col, cen, half, note, scale))
    return out


def read_ranked(img, at, spec):
    """Several dashed or dotted curves in one panel, told apart by their order in y. In a
    window of columns around x the dark pieces are grouped where they are more than
    `sep` px apart in y; with `n` groups found, the `rank`-th from the top is the series
    (rank 0 = top). The value is interpolated between the pieces nearest x on either
    side; fewer or more than `n` groups (curves touching) gives no value."""
    cal = calibrate(img, spec)
    xa, ya = cal["x"], cal["y"]
    m = interior(cal, spec, inset=spec.get("inset"))
    scale = spec.get("scale", 1.0)
    W = m.shape[1]
    w = int(spec.get("window", 0.006) * W)
    sep = spec.get("sep", 0.006) * W
    n, rank = spec["n"], spec["rank"]
    out = []
    for x in at:
        col = xcol(cal, spec, x)
        ci = int(np.floor(col))
        pts = []
        for c in range(ci - w, ci + w + 1):
            if 0 <= c < W:
                pts += [(c, cen, L) for cen, L in col_runs(m, c)]
        if not pts:
            out.append({"x": float(x), "y": None, "note": "no curve pixel near this x"})
            continue
        pts.sort(key=lambda t: t[1])
        groups = [[pts[0]]]
        for p in pts[1:]:
            if p[1] - groups[-1][-1][1] > sep:
                groups.append([p])
            else:
                groups[-1].append(p)
        if len(groups) != n:
            out.append({"x": float(x), "y": None,
                        "note": f"{len(groups)} separate curves near this x, not {n}: curves touch"})
            continue
        g = groups[rank]
        thick = float(np.median([p[2] for p in g]))
        lefts = [p for p in g if p[0] + 0.5 <= col]
        rights = [p for p in g if p[0] + 0.5 >= col]
        if lefts and rights:
            pl = max(lefts, key=lambda p: p[0])
            pr = min(rights, key=lambda p: p[0])
            if pr[0] == pl[0]:
                cen, jump, L = pl[1], 0.0, pl[2]
            else:
                wt = (col - pl[0] - 0.5) / (pr[0] - pl[0])
                cen = (1 - wt) * pl[1] + wt * pr[1]
                jump, L = 0.5 * abs(pr[1] - pl[1]), max(pl[2], pr[2])
            how = f"pieces {pl[0] - ci} and {pr[0] - ci} px from x"
        else:
            p = min(g, key=lambda p: abs(p[0] - col))
            cen, L, jump = p[1], p[2], 0.0
            how = f"nearest piece {p[0] - ci} px from x"
        # the local slope (from the pieces within the window) times the x misfit
        cs = np.array([p[0] for p in g], float)
        ys = np.array([p[1] for p in g], float)
        slope = 0.0
        if len(set(cs)) > 2:
            for side in (cs <= col, cs >= col):
                if len(set(cs[side])) > 1:
                    slope = max(slope, abs(np.polyfit(cs[side], ys[side], 1)[0]))
        half = 0.5 * L + ya["misfit"] + 1.0 + jump + min(slope, 20.0) * xa["misfit"]
        out.append(_value(cal, x, col, cen, half,
                          f"curve {rank + 1} of {n} from the top; line {thick:.0f} px; {how}", scale))
    return out


def symbol_template(m, cal, box_data):
    """The symbol inside a rectangle given in data coordinates (a legend entry, or one
    plotted symbol): the largest dark component there. When it crosses the whole box, a
    plot line runs through the symbol: the line is located where it enters and leaves the
    box and a straight band of its thickness between them is removed. The symbol's shape
    is the convex hull of its ink (the symbols are convex); the anchor is
    that shape's centroid: the centre of a square or circle, and for gnuplot's triangles
    within 0.04 of the symbol size of the data point."""
    xa, ya = cal["x"], cal["y"]
    x0, x1, y0, y1 = box_data
    c0, c1 = sorted((int(to_px(xa, x0)), int(to_px(xa, x1))))
    r0, r1 = sorted((int(to_px(ya, y0)), int(to_px(ya, y1))))
    sub = m[r0:r1, c0:c1]
    lab, k = ndimage.label(sub, structure=np.ones((3, 3)))
    if k == 0:
        raise ValueError("no symbol found")
    sizes = ndimage.sum(sub, lab, range(1, k + 1))
    comp = lab == int(np.argmax(sizes)) + 1
    H, W = comp.shape
    how = ""
    left_runs = col_runs(comp, 0)
    right_runs = col_runs(comp, W - 1)
    if left_runs and right_runs:
        # a plot line crosses the box: where it enters and leaves, a straight band between
        (ya0, t0), (ya1, t1) = left_runs[0], right_runs[0]
        rr = np.arange(H)[:, None]
        cc = np.arange(W)[None, :]
        centre = ya0 + (ya1 - ya0) * cc / max(W - 1, 1)
        comp = comp & ~(np.abs(rr + 0.5 - centre) <= 0.5 * max(t0, t1) + 1.5)
        how = "; the plot line through it removed"
    rows, cols = np.where(comp)
    if len(rows) == 0:
        raise ValueError("symbol vanished")
    # convex symbols: the shape is the convex hull of the ink (pixel corners), which also
    # closes the gaps a removed line leaves in the outline
    pts = np.concatenate([np.c_[rows + dr, cols + dc] for dr in (0, 1) for dc in (0, 1)]).astype(float)
    tri = Delaunay(pts)
    gr, gc = np.mgrid[0:H, 0:W]
    shape = (tri.find_simplex(np.c_[gr.ravel() + 0.5, gc.ravel() + 0.5]) >= 0).reshape(H, W)
    runs = [len(g) for c in range(W) for g in _groups(np.where(comp[:, c])[0])]
    lw = float(np.argmax(np.bincount(runs))) if runs else 2.0   # the outline's commonest thickness
    ra, rb, ca, cb = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
    tpl = comp[ra:rb, ca:cb]
    cy, cx = ndimage.center_of_mass(shape)
    anchor = (cy + 0.5 - ra, cx + 0.5 - ca)
    return tpl, anchor, f"filled-shape centroid, line {lw:.0f} px{how}"


def read_markers(img, at, spec):
    """Plotted symbols of one series, matched to a template symbol cut from the same
    image ('template': a rectangle in data coordinates around that series' legend entry
    or one clear symbol). At each x the template is slid over all rows within a window
    of columns around x; the score is the fraction of the template's ink found dark
    (within one pixel) in the figure, less, with 'solid_check', the ink inside the
    outline that the template lacks (so an open circle does not take a half-filled
    one). The value is the template's anchor at the best match, or at the middle of the
    rows matching as well (a symbol drawn over a like one). Interval: half the symbol's
    line thickness, the misfit, one pixel, half that run of rows, 3% of the symbol height
    (centroid against data point), and the score's shortfall from 1 times the symbol
    height (symbols overlapping)."""
    cal = calibrate(img, spec)
    xa, ya = cal["x"], cal["y"]
    m = cal["mask"]
    scale = spec.get("scale", 1.0)
    tpl, anchor, how = symbol_template(m, cal, spec["template"])
    th, tw = tpl.shape
    t_ink = float(tpl.sum())
    md = ndimage.binary_dilation(m, iterations=1).astype(float)
    hull = ndimage.binary_fill_holes(tpl) & ~ndimage.binary_dilation(tpl, iterations=2)
    left, right, top, bottom = cal["frame"]
    lw = float(np.median([len(g) for g in _groups(np.where(tpl[:, tw // 2])[0])] or [2]))
    out = []
    for x in at:
        col = xcol(cal, spec, x)
        c_a = int(round(col - anchor[1]))       # template column for an exact x
        d = max(int(0.4 * tw), 3)
        c0, c1 = max(c_a - d, 0), min(c_a + d + tw, m.shape[1])
        strip = md[:, c0:c1]
        score = signal.correlate(strip, tpl.astype(float), mode="valid", method="fft") / t_ink
        if spec.get("solid_check") and hull.any():
            extra = signal.correlate(m[:, c0:c1].astype(float), hull.astype(float), mode="valid", method="fft")
            score = score - np.clip(extra, 0, None) / t_ink
        # keep placements inside the frame
        score[:top[1] + 1, :] = -1
        score[max(bottom[0] - th, 0):, :] = -1
        offs = np.arange(score.shape[1]) + c0 - c_a
        score[:, np.abs(offs) > d] = -1
        r, j = np.unravel_index(int(np.argmax(score)), score.shape)
        if spec.get("pick") == "lowest":
            # of the separate matches (rows more than a symbol height apart), the lowest
            good = np.where(score.max(axis=1) >= spec.get("min_score", 0.85))[0]
            if len(good):
                grp = _groups(good, gap=th // 2)[-1]
                sub = score[grp[0]:grp[-1] + 1]
                rr, j = np.unravel_index(int(np.argmax(sub)), sub.shape)
                r = grp[0] + rr
        s = float(score[r, j])
        if s < spec.get("min_score", 0.85):
            out.append({"x": float(x), "y": None,
                        "note": f"no symbol of this series at this x (best score {s:.2f})"})
            continue
        # rows that match as well (within 0.01) in this column: a symbol drawn over a like one
        # leaves a plateau; the reading is its middle and the interval covers it
        lo_r = r
        while lo_r - 1 >= 0 and score[lo_r - 1, j] >= s - 0.01:
            lo_r -= 1
        hi_r = r
        while hi_r + 1 < score.shape[0] and score[hi_r + 1, j] >= s - 0.01:
            hi_r += 1
        cen = 0.5 * (lo_r + hi_r) + anchor[0]
        # + 3% of the symbol height: the centroid of a gnuplot triangle is that far from its point
        half = 0.5 * lw + ya["misfit"] + 1.0 + (1.0 - s) * th + 0.5 * (hi_r - lo_r) + 0.03 * th
        o = _value(cal, x, c0 + j + anchor[1], cen, half,
                   f"symbol {th}x{tw} px, anchor {how}, match score {s:.2f} over {hi_r - lo_r + 1} rows, "
                   f"{int(offs[j])} px from the x column", scale)
        out.append(o)
    return out
