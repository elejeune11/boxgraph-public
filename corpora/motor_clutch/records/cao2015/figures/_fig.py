"""Shared reading code for the figures of cao2015.

Each reading file in this folder is a stub giving one panel's printed axis labels and one
series (its colour and a seed point on it, or the bars to read), and calls `read_spec` or
`read_bars_spec`. Stubs pin this file by SHA-256, so a change here forces every stub to be
re-checked. Adapted from the shared code of alonsomatilla2023 (same method).

Everything is found in the image:
  axes    the left axis is the leftmost long dark vertical stroke of the crop, the bottom
          axis the lowest long dark horizontal stroke (long: at least `long_frac` of the
          longest such stroke). Tick marks are short dark strokes perpendicular to an axis,
          inside the box ('in', rising from the bottom axis and running right from the left
          axis, pooled with those hanging from the top line and running left from the right
          line) or outside it ('out'). The longer ones (at least `major` x the longest) are
          matched, in pixel order, to the printed labels the stub gives (the only paper values
          used); with more strokes than labels the subset with the smallest misfit of a
          straight line is used. A label at a box line itself ('x0_at_axis', 'x_end_at_axis',
          'y0_at_axis', 'y_end_at_axis') is placed at that line's centre. The largest
          residual (at least half a pixel) is the axis misfit.
  curves  pixels within a colour distance `tol` of the series colour (and nearer to it than
          to the stub's other colours), inside the box, outside blanked regions (legend,
          labels, insets). The curve is followed column by column from the seed, keeping
          the run nearest the previous centre; gaps are bridged by linear interpolation
          between the traced columns either side.
  bars    each bar is given by a column range that contains it; its top is the topmost
          long horizontal dark (or fill-coloured) run in that range away from its centre;
          the error bar is the dark vertical stem at the bar's centre: its upper end is the
          top of the stem above the bar, its lower end the bottom of the stem inside an open
          bar, or the mirror of the upper end when the stem is hidden in a filled bar.

Intervals (95%): half the line thickness, the y misfit, one pixel, half the jump across a
bridged gap, and the local slope times the x misfit. Bar ends: the y misfit, one pixel and
half the line thickness.
"""
from itertools import combinations

import numpy as np


def gray(img):
    return img.astype(float).mean(axis=2)


def sat(img):
    f = img.astype(float)
    return f.max(axis=2) - f.min(axis=2)


def dark(img, thr=110, smax=70):
    return (gray(img) < thr) & (sat(img) < smax)


def _groups(idx, gap=1):
    idx = np.asarray(sorted(idx))
    if len(idx) == 0:
        return []
    cut = np.where(np.diff(idx) > gap)[0] + 1
    return [g for g in np.split(idx, cut) if len(g)]


def _longest(v, gap=2):
    on = np.where(v)[0]
    best, bs = 0, 0
    for g in _groups(on, gap=gap):
        n = int(g[-1] - g[0] + 1)
        if n > best:
            best, bs = n, int(g[0])
    return best, bs


def _extend(cnt, g):
    """Widen a group of line columns (rows) to its neighbours still half as long."""
    a, b = int(g[0]), int(g[-1])
    thr = 0.5 * cnt[a:b + 1].max()
    while a > 0 and cnt[a - 1] >= thr:
        a -= 1
    while b + 1 < len(cnt) and cnt[b + 1] >= thr:
        b += 1
    return np.arange(a, b + 1)


def axes_lines(img, spec):
    """Left, bottom, top and right lines of the plot: the outermost long dark strokes."""
    m = dark(img, spec.get("thr", 110), spec.get("smax", 70))
    H, W = m.shape
    frac = spec.get("long_frac", 0.7)
    colrun = np.array([_longest(m[:, c])[0] for c in range(W)], float)
    colrun[:int(spec.get("left_from", 0))] = 0
    rowrun = np.array([_longest(m[r, :])[0] for r in range(H)], float)
    rowrun[int(spec.get("bottom_to", H)):] = 0
    cg = _groups(np.where(colrun >= frac * colrun.max())[0])
    rg = _groups(np.where(rowrun >= frac * rowrun.max())[0])
    lg, rgt = _extend(colrun, cg[0]), _extend(colrun, cg[-1])
    bg, tg = _extend(rowrun, rg[-1]), _extend(rowrun, rg[0])
    n, s = _longest(m[:, lg].any(axis=1))
    left = {"c0": int(lg[0]), "c1": int(lg[-1]), "r0": s, "r1": s + n - 1}
    n, s = _longest(m[bg, :].any(axis=0))
    bottom = {"r0": int(bg[0]), "r1": int(bg[-1]), "c0": s, "c1": s + n - 1}
    top = {"r0": int(tg[0]), "r1": int(tg[-1])}
    right = {"c0": int(rgt[0]), "c1": int(rgt[-1])}
    return left, bottom, top, right


def _runs_from(m, start, step, axis, fixed, rng, max_len):
    """Length of the dark run starting at `start` and moving by `step`, for each position in rng."""
    out = {}
    for p in rng:
        n, q = 0, start
        while 0 <= q < (m.shape[0] if axis == "row" else m.shape[1]) and n <= max_len:
            v = m[q, p] if axis == "row" else m[p, q]
            if not v:
                break
            n += 1
            q += step
        out[p] = n
    return out


def ticks(img, lines, which, spec):
    m = dark(img, spec.get("thr", 110), spec.get("smax", 70))
    left, bottom, top, right = lines
    lo, hi = spec.get("tick_len", (8, 80))
    side = spec.get("ticks", "in")
    sets = []
    if which == "x":
        rng = range(left["c1"] + 3, right["c0"] - 2) if side == "in" else range(left["c0"] - 2, bottom["c1"] + 3)
        if side == "in":
            sets.append(_runs_from(m, bottom["r0"] - 1, -1, "row", None, rng, hi))
            sets.append(_runs_from(m, top["r1"] + 1, 1, "row", None, rng, hi))
        else:
            sets.append(_runs_from(m, bottom["r1"] + 1, 1, "row", None, rng, hi))
    else:
        rng = range(top["r1"] + 3, bottom["r0"] - 2) if side == "in" else range(left["r0"] - 2, bottom["r1"] + 3)
        if side == "in":
            sets.append(_runs_from(m, left["c1"] + 1, 1, "col", None, rng, hi))
            sets.append(_runs_from(m, right["c0"] - 1, -1, "col", None, rng, hi))
        else:
            sets.append(_runs_from(m, left["c0"] - 1, -1, "col", None, rng, hi))
    found = []
    for runs in sets:
        good = [p for p, n in runs.items() if lo <= n <= hi]
        out = []
        for g in _groups(good):
            L = max(runs[p] for p in g)
            g = [p for p in g if runs[p] >= 0.8 * L]
            if g[-1] - g[0] + 1 > max(25, 0.012 * m.shape[1]):
                continue
            out.append(((g[0] + g[-1]) / 2.0 + 0.5, L))
        if out:
            Lmax = max(n for _, n in out)
            found += [p for p, n in out if n >= spec.get("major", 0.6) * Lmax]
    pooled = []
    for p in sorted(found):
        if pooled and p - pooled[-1][-1] <= max(4, 0.006 * m.shape[1]):
            pooled[-1].append(p)
        else:
            pooled.append([p])
    return [float(np.mean(g)) for g in pooled]


def fit_axis(pix, labels, scale="linear"):
    vals = np.array([np.log10(v) if scale == "log10" else v for v in labels], float)
    pix = sorted(pix)
    n = len(vals)
    if len(pix) < n:
        raise ValueError(f"found {len(pix)} ticks for {n} labels: {pix}")
    best = None
    for sub in ([pix] if len(pix) == n else combinations(pix, n)):
        p = np.array(sub)
        b, a = np.polyfit(vals, p, 1)
        res = float(np.max(np.abs(p - (a + b * vals))))
        if best is None or res < best[0]:
            best = (res, a, b, list(p))
    res, a, b, used = best
    return {"a": a, "b": b, "misfit": max(res, 0.5), "scale": scale, "marks": used}


def fit_anchored(anchors, cands, values, scale="linear"):
    """Ticks of equal length at every `values` step (labelled or not): a first line through
    the anchors (labels at the box lines), then every candidate tick within a third of the
    tick spacing of a predicted tick position is matched to that value and all are refitted."""
    f = (lambda v: np.log10(v)) if scale == "log10" else (lambda v: v)
    av = np.array([f(v) for _, v in anchors], float)
    ap = np.array([p for p, _ in anchors], float)
    b, a = np.polyfit(av, ap, 1)
    vals = sorted(f(v) for v in values)
    step = min(abs(b * (vals[i + 1] - vals[i])) for i in range(len(vals) - 1))
    pts = list(zip(ap, av))
    for v in vals:
        pred = a + b * v
        near = [c for c in cands if abs(c - pred) <= step / 3]
        if near:
            pts.append((min(near, key=lambda c: abs(c - pred)), v))
    p = np.array([q for q, _ in pts])
    u = np.array([v for _, v in pts])
    b, a = np.polyfit(u, p, 1)
    res = float(np.max(np.abs(p - (a + b * u))))
    return {"a": a, "b": b, "misfit": max(res, 0.5), "scale": scale, "marks": list(p)}


def to_px(ax, v):
    u = np.log10(v) if ax["scale"] == "log10" else v
    return ax["a"] + ax["b"] * u


def to_val(ax, p):
    u = (p - ax["a"]) / ax["b"]
    return float(10 ** u) if ax["scale"] == "log10" else float(u)


def zero_line(img, lines, spec):
    """Centre row of the long dark horizontal line drawn across the box between its top and
    bottom lines (the y = 0 line of a growth-rate plot)."""
    m = dark(img, spec.get("thr", 110), spec.get("smax", 70))
    left, bottom, top, right = lines
    w = right["c0"] - left["c1"] - 1
    rows = [r for r in range(top["r1"] + 3, bottom["r0"] - 2)
            if _longest(m[r, left["c1"] + 1:right["c0"]])[0] >= 0.7 * w]
    if not rows:
        raise ValueError("no zero line found")
    g = max(_groups(rows), key=len)
    return (g[0] + g[-1]) / 2.0 + 0.5


def grid_lines(img, lines, spec):
    """Columns and rows of light grey grid lines inside the box (long runs of grey pixels)."""
    g = gray(img)
    s = sat(img)
    lo, hi = spec.get("grid_gray", (150, 238))
    gm = (g >= lo) & (g <= hi) & (s < 40)
    left, bottom, top, right = lines
    r0, r1, c0, c1 = top["r1"] + 2, bottom["r0"] - 1, left["c1"] + 2, right["c0"] - 1
    sub = gm[r0:r1, c0:c1]
    colfrac = sub.mean(axis=0)
    rowfrac = sub.mean(axis=1)
    frac = spec.get("grid_frac", 0.5)
    cols = [(float(np.mean(gr)) + c0 + 0.5) for gr in _groups(np.where(colfrac >= frac)[0])]
    rows = [(float(np.mean(gr)) + r0 + 0.5) for gr in _groups(np.where(rowfrac >= frac)[0])]
    return cols, rows


def calibrate(img, spec, need_x=True):
    lines = axes_lines(img, spec)
    left, bottom, top, right = lines
    ya_spec = spec["y"]
    ybot, ytop = (bottom["r0"] + bottom["r1"]) / 2.0 + 0.5, (top["r0"] + top["r1"]) / 2.0 + 0.5
    if spec.get("grid"):                  # labels at light grey grid lines (and no tick marks)
        gx, gy = grid_lines(img, lines, spec)
        ya = fit_axis(gy, ya_spec["labels"], ya_spec.get("scale", "linear"))
        xa = fit_axis(gx, spec["x"]["labels"], spec["x"].get("scale", "linear")) if need_x else None
        box = (left["c1"] + 1, top["r1"] + 1, right["c0"], bottom["r0"])
        return {"x": xa, "y": ya, "box": box, "lines": lines}
    if "tick_values" in ya_spec:          # labels at box lines (or a zero line), equal ticks at every step
        yt = ticks(img, lines, "y", dict(spec, major=0.0))
        anchors = []
        if ya_spec.get("lo_line") is not None:
            anchors.append((ybot, ya_spec["lo_line"]))
        if ya_spec.get("hi_line") is not None:
            anchors.append((ytop, ya_spec["hi_line"]))
        if ya_spec.get("zero_line") is not None:
            anchors.append((zero_line(img, lines, spec), ya_spec["zero_line"]))
        ya = fit_anchored(anchors, yt, ya_spec["tick_values"], ya_spec.get("scale", "linear"))
    else:
        yt = ticks(img, lines, "y", spec)
        if ya_spec.get("y0_at_axis"):
            yt = yt + [ybot]
        if ya_spec.get("y_end_at_axis"):
            yt = yt + [ytop]
        ya = fit_axis(yt, ya_spec["labels"], ya_spec.get("scale", "linear"))
    xa = None
    if need_x:
        xs = spec["x"]
        xl, xr = (left["c0"] + left["c1"]) / 2.0 + 0.5, (right["c0"] + right["c1"]) / 2.0 + 0.5
        if "tick_values" in xs:
            xt = ticks(img, lines, "x", dict(spec, major=0.0))
            xa = fit_anchored([(xl, xs["lo_line"]), (xr, xs["hi_line"])], xt, xs["tick_values"],
                              xs.get("scale", "linear"))
        else:
            xt = ticks(img, lines, "x", spec)
            if xs.get("x0_at_axis"):
                xt = xt + [xl]
            if xs.get("x_end_at_axis"):
                xt = xt + [xr]
            xa = fit_axis(xt, xs["labels"], xs.get("scale", "linear"))
    box = (left["c1"] + 1, top["r1"] + 1 if spec.get("box_top", True) else left["r0"], right["c0"], bottom["r0"])
    return {"x": xa, "y": ya, "box": box, "lines": lines}


def colour_mask(img, color, others=(), tol=60):
    f = img.astype(float)
    d = np.sqrt(((f - np.array(color, float)) ** 2).sum(axis=2))
    m = d < tol
    for o in others:
        m &= d <= np.sqrt(((f - np.array(o, float)) ** 2).sum(axis=2))
    return m


def _runs(col, min_run):
    return [(float(g[0]), float(g[-1] + 1)) for g in _groups(np.where(col)[0]) if g[-1] + 1 - g[0] >= min_run]


def trace(mask, c_from, c_to, seed, min_run=3, max_jump=40):
    runs = {c: _runs(mask[:, c], min_run) for c in range(c_from, c_to)}
    start = int(seed[0])
    if not runs.get(start):
        cands = [c for c in runs if runs[c] and abs(c - start) <= 15]
        if not cands:
            return {}
        start = min(cands, key=lambda c: abs(c - start))
    a, b = min(runs[start], key=lambda t: abs((t[0] + t[1]) / 2 - seed[1]))
    out = {start: ((a + b) / 2, b - a)}
    for d in (1, -1):
        prev, miss, c = out[start][0], 0, start + d
        while c_from <= c < c_to:
            rs = runs[c]
            if rs:
                cen = [((a + b) / 2, b - a) for a, b in rs]
                cb = min(cen, key=lambda t: abs(t[0] - prev))
                if abs(cb[0] - prev) < max_jump + 6 * miss + cb[1]:
                    out[c] = cb
                    prev, miss = cb[0], 0
                else:
                    miss += 1
            else:
                miss += 1
            if miss > 400:
                break
            c += d
    return out


def read_curve(img, spec, at):
    cal = calibrate(img, spec)
    xa, ya = cal["x"], cal["y"]
    c0, r0, c1, r1 = cal["box"]
    m = colour_mask(img, spec["color"], spec.get("others", ()), spec.get("tol", 60))
    keep = np.zeros_like(m)
    pad = spec.get("inset", 3)
    keep[int(r0) + pad - spec.get("above", 0):int(r1) - pad + spec.get("below", 0), int(c0) + pad:int(c1) - pad] = True
    for (a, b, c, d) in spec.get("blank", []):
        keep[b:d, a:c] = False
    m &= keep
    tr = trace(m, int(c0) + pad, int(c1) - pad, spec["seed"], spec.get("min_run", 3), spec.get("max_jump", 40))
    if not tr:
        return [{"x": float(x), "y": None, "note": "curve not found"} for x in at]
    thick = float(np.median([L for _, L in tr.values()]))
    gap_max = spec.get("gap", 60)
    out = []
    for x in at:
        col = float(to_px(xa, x))
        ci = int(np.floor(col))
        lft = [c for c in tr if ci - gap_max <= c <= ci]
        rgt = [c for c in tr if ci <= c <= ci + gap_max]
        extra, how = 0.0, ""
        if lft and rgt:
            cl_, cr_ = max(lft), min(rgt)
            if cl_ == cr_:
                cen, L = tr[cl_]
            else:
                w = min(max((col - (cl_ + 0.5)) / (cr_ - cl_), 0.0), 1.0)
                cen = (1 - w) * tr[cl_][0] + w * tr[cr_][0]
                L = max(tr[cl_][1], tr[cr_][1])
                extra = 0.5 * abs(tr[cr_][0] - tr[cl_][0])
                how = f"; interpolated across a gap of {cr_ - cl_} columns"
        else:
            cn = min(tr, key=lambda c: abs(c - ci))
            if abs(cn - ci) > spec.get("edge", 12):
                out.append({"x": float(x), "y": None, "note": "no pixel of this series near this x"})
                continue
            cen, L = tr[cn]
            how = f"; nearest traced column {abs(cn - ci)} px away"
        half = 0.5 * thick + 0.5 * max(L - thick, 0.0) + ya["misfit"] + 1.0 + extra
        near = sorted(c for c in tr if abs(c - ci) <= 6)
        if len(near) > 2:
            ys_ = np.array([tr[c][0] for c in near])
            slope = float(np.max(np.abs(np.diff(ys_)) / np.diff(np.array(near, float))))
            half += min(slope, 20.0) * xa["misfit"]
        y = to_val(ya, cen)
        a1, a2 = to_val(ya, cen - half), to_val(ya, cen + half)
        out.append({"x": float(x), "y": y, "lo": min(a1, a2), "hi": max(a1, a2), "px": [col, cen],
                    "px_lo": cen - half, "px_hi": cen + half,
                    "note": f"line {thick:.0f} px, run {L:.0f} px; x misfit {xa['misfit']:.1f} px "
                            f"({len(xa['marks'])} ticks), y misfit {ya['misfit']:.1f} px ({len(ya['marks'])} ticks)" + how})
    return out


def read_bars(img, spec):
    """Bars given by column ranges `bars`: [{x, cols: [c0, c1], filled: bool}]."""
    cal = calibrate(img, spec, need_x=False)
    ya = cal["ya"] if "ya" in cal else cal["y"]
    m = dark(img, spec.get("thr", 110), spec.get("smax", 70))
    fill = m if not spec.get("fill_color") else (m | colour_mask(img, spec["fill_color"], tol=spec.get("fill_tol", 40)))
    bottom_r = cal["lines"][1]["r0"]
    out = []
    outline = None
    for b in spec["bars"]:
        c0, c1 = b["cols"]
        sub = fill[:bottom_r, c0:c1]
        rowfrac = sub.mean(axis=1)
        # the bar's top line: the topmost row where most of the range is dark, with the bar below
        cand = np.where(rowfrac >= 0.8)[0]
        if len(cand) == 0:
            out.append({"x": b["x"], "y": None, "note": "bar top not found"})
            continue
        g = _groups(cand)[0]
        top0, top1 = int(g[0]), int(g[-1])
        if b.get("filled"):
            # a filled bar has no separate top line: take the outline thickness of the open bars
            # of the panel (read first), or the stub's `line`, below the top edge
            line = outline if outline else spec.get("line", 4)
            top1 = top0 + int(round(line)) - 1
        else:
            line = top1 - top0 + 1
            outline = line
        # the stem: the dark column nearest the range centre above the top line
        cen_c = (c0 + c1) // 2
        win = range(cen_c - spec.get("stem_search", 15), cen_c + spec.get("stem_search", 15) + 1)
        above = {c: 0 for c in win}
        for c in win:
            r = top0 - 1
            while r >= 0 and m[r, c]:
                above[c] += 1
                r -= 1
        sc = max(win, key=lambda c: above[c])
        stem_cols = [c for c in win if above[c] >= 0.7 * above[sc]]
        sc = int(round(np.mean(stem_cols)))
        up = top0 - above[sc]
        half_bar = 0.5 * line + ya["misfit"] + 1.0
        ytop = (top0 + top1) / 2.0 + 0.5
        y = to_val(ya, ytop)
        note = f"bar top line {top0}-{top1}; y misfit {ya['misfit']:.1f} px ({len(ya['marks'])} ticks)"
        row = {"x": b["x"], "y": y, "lo": to_val(ya, ytop + half_bar), "hi": to_val(ya, ytop - half_bar),
               "px": [float(sc), ytop], "px_lo": ytop - half_bar, "px_hi": ytop + half_bar}
        if above[sc] >= 3:
            # the cap: rows from the top of the stem down where the dark run across the stem
            # is much wider than the stem; the end of the error bar is the cap's centre line
            stem_w = len(stem_cols)
            r, cap = up, 0
            while r < top0:
                n = 0
                c = sc
                while c > 0 and m[r, c - 1]:
                    c -= 1
                e = sc
                while e + 1 < m.shape[1] and m[r, e + 1]:
                    e += 1
                n = e - c + 1
                if n < 3 * stem_w:
                    break
                cap += 1
                r += 1
            hi_px = up + max(cap, 1) / 2.0
            if b.get("filled"):
                lo_px = 2 * ytop - hi_px
                note += "; lower end hidden in the filled bar, taken as the mirror of the upper"
            else:
                r = top1 + 1
                while r < bottom_r and m[r, sc]:
                    r += 1
                lo_px = r - 0.5 if r - 1 > top1 else 2 * ytop - hi_px
                if r - 1 <= top1:
                    note += "; lower end not visible below the top line, taken as the mirror of the upper"
            e = ya["misfit"] + 1.0
            row.update(bar_hi=to_val(ya, hi_px), bar_lo=to_val(ya, lo_px),
                       bar_hi_outer=to_val(ya, hi_px - e), bar_lo_outer=to_val(ya, lo_px + e))
            note += f"; error bar rows {hi_px:.0f}-{lo_px:.0f}"
        else:
            note += "; no error bar stem found above the bar"
        row["note"] = note
        out.append(row)
    return out


def scaled(spec, width):
    """Pixel positions in a stub are given for a crop `ref_width` px wide; scale them."""
    f = width / float(spec.get("ref_width", width))
    s = dict(spec)
    if "seed" in spec:
        s["seed"] = (spec["seed"][0] * f, spec["seed"][1] * f)
    s["blank"] = [[int(v * f) for v in b] for b in spec.get("blank", [])]
    lo, hi = spec.get("tick_len", (8, 80))
    s["tick_len"] = (max(int(lo * f), 4), int(hi * f))
    s["max_jump"] = spec.get("max_jump", 40) * f
    s["gap"] = int(spec.get("gap", 60) * f)
    s["edge"] = int(spec.get("edge", 12) * f)
    s["inset"] = max(int(spec.get("inset", 3) * f), 2)
    s["left_from"] = int(spec.get("left_from", 0) * f)
    if "bottom_to" in spec:
        s["bottom_to"] = int(spec["bottom_to"] * f)
    if "bars" in spec:
        s["bars"] = [dict(b, cols=[int(b["cols"][0] * f), int(b["cols"][1] * f)]) for b in spec["bars"]]
    return s


def read_spec(image, at, spec):
    return read_curve(image, scaled(spec, image.shape[1]), at)


def read_bars_spec(image, at, spec):
    return read_bars(image, scaled(spec, image.shape[1]))
