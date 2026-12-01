"""Second-pass reading code for prahl2018 (added beside _kit.py, which is left unchanged so that the
first pass's readings stay as they were). Uses _kit.py's calibration.

read_colour_band: a thick coloured curve partly covered by markers of another colour (Fig. 1F: the red
fit under the black FRAP circles). At each x, the rows of that colour within +-cfg['band'] columns of
the x position, and below the value cfg['y_max'] (which keeps out a legend line drawn higher in the
axes), are collected; the value is their median row. The interval spans the rows from the 10th to the
90th percentile of those rows (the stroke height, widened where the curve is steep or ragged) plus
the axis misfit. Positions with fewer than cfg['min_px'] pixels of the colour are reported unread.
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("prahl2018_kit_base", Path(__file__).with_name("_kit.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)


def calibrate_anchored(img, cfg):
    """Axes for plots whose y axis is partly covered by markers sitting on it (Fig. 6: the points at
    ksub = 0.01 lie on the y axis line, break it and hide a tick). y: the first label is at the x axis line
    (the box corner); the last label is the highest tick found; the labels in between are evenly
    spaced. Tick candidates on the outer side of the axis whose length is within 20% of the commonest
    tick length are matched to the nearest expected position (within 8% of a step); the axis is the
    least-squares fit through the matched ticks and the corner, its misfit reported. x (log): the
    first and last labels at the two box corners (the left end of the x axis line and its right end)."""
    from boxgraph import digitize as D
    K.OPTS.clear()
    K.OPTS.update({k: cfg[k] for k in ("max_width", "tick_tol", "xmajor_len") if k in cfg})
    bk = K.black(img)
    L = K.axis_lines(bk)
    yl = cfg["ylabels"]
    cand = [(r, n) for r, n, side in K._tick_candidates(bk, L["ycol"], L["yw"] / 2, 0, L["xrow"] - L["xw"], "y")
            if side == -1]
    lens = np.array([n for _, n in cand])
    vals, counts = np.unique(lens, return_counts=True)
    common = float(vals[np.argmax(counts)])
    ticks = sorted(r for r, n in cand if abs(n - common) <= 0.2 * common)
    r0 = float(L["xrow"])
    rtop = min(ticks)
    # a marker on the y axis breaks the axis line, so its longest run can stop below the marker:
    # the axis reaches at least the highest tick
    L["ytop"] = int(min(L["ytop"], rtop - L["xw"]))
    # likewise a marker on the x axis breaks the x axis line: follow the line's row band to the
    # right across gaps no wider than a marker (cfg 'x_gap', px) to find its right end
    band = bk[int(L["xrow"] - L["xw"] / 2):int(L["xrow"] + L["xw"] / 2) + 1].sum(axis=0) >= 0.6 * L["xw"]
    c, last = int(L["ycol"]), int(L["ycol"])
    while c < bk.shape[1]:
        if band[c]:
            last = c
        elif c - last > cfg.get("x_gap", 120):
            break
        c += 1
    L["xright"] = max(L["xright"], last)
    step = (r0 - rtop) / (len(yl) - 1)
    marks = [(r0, yl[0])]
    for r in ticks:
        k = (r0 - r) / step
        i = int(round(k))
        if 1 <= i < len(yl) and abs(k - i) <= 0.08:
            marks.append((r, yl[i]))
    ya = D.Axis(cfg.get("yscale", "linear"), marks)
    # x: the end labels sit at the box corners (the decade ticks merge with the minor ticks at
    # this size, so they are not matched); the read-back x of each marker is in its note
    xl = cfg["xlabels"]
    xa = D.Axis(cfg.get("xscale", "log10"), [(L["ycol"], xl[0]), (float(L["xright"]), xl[-1])])
    info = {"lines": L, "x_ticks": [], "ynote": f"first label at the x axis line, {len(marks) - 1} of {len(yl) - 1} other ticks matched",
            "xnote": "end labels at the box corners", "y_res": ya.residual_px, "x_res": xa.residual_px}
    return xa, ya, info


def _with_anchored(reader):
    def run(img, at, cfg):
        saved = K._cal
        K._cal = lambda im, c: calibrate_anchored(im, c)
        try:
            return reader(img, at, cfg)
        finally:
            K._cal = saved
    return run


read_open_circles_anchored = _with_anchored(lambda img, at, cfg: K.read_open_circles(img, at, cfg))
read_coloured_points_anchored = _with_anchored(lambda img, at, cfg: K.read_coloured_points(img, at, cfg))


def read_bars_on_ticks(img, at, cfg):
    """Histogram bars centred on x tick marks (Fig. S1D). The bar heights are _kit.py's
    `read_bar_tops` (bars counted from the left). The x axis is the evenly spaced tick marks found
    on the x axis line (the box corners are not ticks here: the axis runs past the outer bins), the
    labels matched to every cfg['xevery']-th tick from the low end; each bar's x is its centre
    column on that axis, and a requested x is answered by the bar centred within a quarter tick
    step of it (none: the reading says so)."""
    from boxgraph import digitize as D
    xa_unused, ya, info = K._cal(img, {**cfg, "xlabels": None})
    # the tick marks found by _kit.py's calibration on the x axis line and the top box line (the
    # bottom ticks inside the box are covered by the bars; the top ones are not)
    xt = D.regular_ticks(sorted(info["x_ticks"]), tol=4)
    k = cfg.get("xevery", 1)
    marks = list(zip(xt[::k], cfg["xlabels"]))
    xa = D.Axis("linear", marks)
    step = float(np.median(np.diff(xt)))
    n = cfg["n_bars"]
    bars = K.read_bar_tops(img, [str(i) for i in range(1, n + 1)], cfg)
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        hit = [b for b in bars if b.get("y") is not None and abs(b["px"][0] - pc) <= 0.25 * step]
        if not hit:
            out.append({"x": float(x), "y": None, "note": f"no bar centred at this x (column {pc:.0f})"})
            continue
        b = dict(hit[0])
        b["x"] = float(x)
        b["note"] += f"; bar centre read back at x = {xa.to_value(b['px'][0]):.4g}; x axis: {len(xt)} ticks, every {k}th labelled, misfit {xa.residual_px:.2f} px"
        out.append(b)
    return out


def read_means_equal_caps(img, at, cfg):
    """Dot plots whose mean line and SEM caps are drawn equally long (Fig. S3D-E), so the longest
    line is not the mean. At each group's category tick, the rows where a black run crosses the
    centre column, is centred on it and is at least 80% as long as the longest such run form
    horizontal strokes. Three strokes: the middle one is the mean, the outer ones the caps. Two
    strokes (a cap merged with the mean line): the mean is somewhere in the thicker stroke, so the
    value is its centre and the interval covers the whole stroke; the bar ends are the far edges of
    the two strokes. One stroke (both caps merged with the mean): the value is its centre, the
    interval and the bar the stroke itself (the SEM is at most the stroke). `at` holds 1-based group
    positions."""
    xa_unused, ya, info = K._cal(img, cfg)
    bk = K.black(img, cfg.get("black", 90))
    centres = K.category_centres(info, cfg["n"])
    L = info["lines"]
    spacing = float(np.median(np.diff(centres)))
    top, bot = int(L["ytop"]) + 2, int(L["xrow"] - L["xw"] / 2) - 1
    h0 = 1.0 + info["y_res"]
    out = []
    for x in at:
        c = int(round(centres[int(round(float(x))) - 1]))
        lens = np.zeros(bk.shape[0], int)
        for r in range(top, bot + 1):
            if not bk[r, c]:
                continue
            a = c
            while a > 0 and bk[r, a - 1]:
                a -= 1
            b = c
            while b < bk.shape[1] - 1 and bk[r, b + 1]:
                b += 1
            if abs((a + b) / 2 - c) <= 0.1 * (b - a) / 2 + 3 and (b - a) <= 1.2 * spacing:
                lens[r] = b - a + 1
        m = lens.max()
        strokes = K._runs([r for r in range(top, bot + 1) if lens[r] >= 0.8 * m])
        # keep the strokes within one cluster (joined by the stem; no wider than a third of the plot)
        strokes = [s for s in strokes if abs((s[0] + s[1]) / 2 - (strokes[len(strokes) // 2][0] + strokes[len(strokes) // 2][1]) / 2) < 0.3 * (bot - top)]
        mid = lambda s: (s[0] + s[1]) / 2  # noqa: E731
        rd = {"x": float(x)}
        if len(strokes) >= 3:
            s0, s1, s2 = strokes[0], strokes[len(strokes) // 2], strokes[-1]
            rm, hh = mid(s1), (s1[1] - s1[0] + 1) / 2
            rt, rb = mid(s0), mid(s2)
            note = f"three strokes: caps at rows {rt:.0f}, {rb:.0f}, mean at row {rm:.0f}"
            rd.update({"bar_hi": ya.to_value(rt), "bar_lo": ya.to_value(rb),
                       "bar_hi_outer": ya.to_value(s0[0] - h0), "bar_lo_outer": ya.to_value(s2[1] + h0),
                       "px_lo": rt, "px_hi": rb})
        elif len(strokes) == 2:
            thick = max(strokes, key=lambda s: s[1] - s[0])
            other = strokes[0] if thick is strokes[1] else strokes[1]
            rm, hh = mid(thick), (thick[1] - thick[0] + 1) / 2
            far = thick[1] if other[0] < thick[0] else thick[0]
            rt, rb = (mid(other), far) if other[0] < thick[0] else (far, mid(other))
            note = f"two strokes: a cap merged with the mean line (rows {thick[0]}-{thick[1]}); the mean is somewhere in that stroke"
            rd.update({"bar_hi": ya.to_value(rt), "bar_lo": ya.to_value(rb),
                       "bar_hi_outer": ya.to_value(rt - h0 - 3), "bar_lo_outer": ya.to_value(rb + h0 + 3),
                       "px_lo": rt, "px_hi": rb})
        else:
            s = strokes[0]
            rm, hh = mid(s), (s[1] - s[0] + 1) / 2
            note = f"one stroke (rows {s[0]}-{s[1]}): caps merged with the mean line, the bar is at most the stroke"
            rd.update({"bar_hi": ya.to_value(s[0]), "bar_lo": ya.to_value(s[1]),
                       "bar_hi_outer": ya.to_value(s[0] - h0), "bar_lo_outer": ya.to_value(s[1] + h0),
                       "px_lo": s[0], "px_hi": s[1]})
        a, b = ya.to_value(rm - hh - h0), ya.to_value(rm + hh + h0)
        rd.update({"y": ya.to_value(rm), "lo": min(a, b), "hi": max(a, b), "px": [c, rm],
                   "note": f"{note}; lines {m} px long; " + K._note(info)})
        out.append(rd)
    return out


def calibrate_box(img, cfg):
    """Axes of a closed box whose four corners carry the end labels (Fig. S4C): the box lines are
    the two columns and the two rows with the most black ink (each line spans the box; text and
    ticks are short); y: the first label on the bottom line, the last on the top line; x: the first
    label on the left line, the last on the right line. The inner tick marks on the left line,
    expected at the labels in between, give the y misfit (reported, and widening every interval)."""
    from boxgraph import digitize as D
    bk = K.black(img)
    colsum, rowsum = bk.sum(axis=0), bk.sum(axis=1)

    def two_lines(s):
        order = np.argsort(s)[::-1]
        first = int(order[0])
        second = next(int(i) for i in order if abs(int(i) - first) > 0.3 * len(s))
        out = []
        for c in sorted((first, second)):
            band = [i for i in range(max(0, c - 8), min(len(s), c + 9)) if s[i] >= 0.7 * s[c]]
            out.append((float(np.mean(band)), len(band)))
        return out
    (lc, lw), (rc, _) = two_lines(colsum)
    (tr, _), (br, bw) = two_lines(rowsum)
    yl, xl = cfg["ylabels"], cfg["xlabels"]
    ya0 = D.Axis(cfg.get("yscale", "linear"), [(br, yl[0]), (tr, yl[-1])])
    # inner ticks on the left line: short black runs to its right
    ticks = []
    for r in range(int(tr) + 5, int(br) - 5):
        n = 0
        c = int(lc + lw / 2 + 1)
        while c < bk.shape[1] and bk[r, c]:
            n += 1
            c += 1
        if 8 <= n <= 60:
            ticks.append(r)
    tick_rows = K._dedupe(ticks, tol=3)
    marks = [(br, yl[0]), (tr, yl[-1])]
    for v in yl[1:-1]:
        p = ya0.to_pixel(v)
        near = [r for r in tick_rows if abs(r - p) < 0.25 * abs(br - tr) / (len(yl) - 1)]
        if near:
            marks.append((min(near, key=lambda r: abs(r - p)), v))
    ya = D.Axis(cfg.get("yscale", "linear"), marks)
    xa = D.Axis(cfg.get("xscale", "log10"), [(lc, xl[0]), (rc, xl[-1])])
    L = {"ycol": lc, "yw": lw, "ytop": tr, "ybot": br, "xrow": br, "xw": bw, "xleft": lc, "xright": rc}
    info = {"lines": L, "x_ticks": [], "ynote": f"box corners labelled, {len(marks) - 2} inner ticks matched",
            "xnote": "end labels at the box corners", "y_res": ya.residual_px, "x_res": xa.residual_px}
    return xa, ya, info


def read_line_box(img, at, cfg):
    """_kit.py's `read_line` on axes from `calibrate_box`."""
    saved = K._cal
    K._cal = lambda im, c: calibrate_box(im, c)
    try:
        return K.read_line(img, at, cfg)
    finally:
        K._cal = saved


def read_colour_band(img, at, cfg):
    xa, ya, info = K._cal(img, cfg)
    m = K.colour(img, cfg["rgb"], cfg.get("tol", 90))
    box, (top, bot, left, right) = K._box_mask(m.shape, info, 2)
    m &= box
    if cfg.get("y_max") is not None:
        rcap = int(np.ceil(ya.to_pixel(float(cfg["y_max"]))))
        m[:rcap] = False
    h0 = info["y_res"]
    band = cfg.get("band", 4)
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        c0, c1 = int(round(pc)) - band, int(round(pc)) + band + 1
        rows = np.nonzero(m[:, c0:c1])[0]
        if rows.size < cfg.get("min_px", 10):
            out.append({"x": float(x), "y": None, "note": f"only {rows.size} px of the curve's colour at this x (covered by markers); " + K._note(info)})
            continue
        rm = float(np.median(rows))
        r10, r90 = float(np.percentile(rows, 10)), float(np.percentile(rows, 90))
        # the x misfit moves the column; on a sloped curve that moves the row
        lo_r, hi_r = r10 - 0.5 - h0, r90 + 0.5 + h0
        a, b = ya.to_value(lo_r), ya.to_value(hi_r)
        out.append({"x": float(x), "y": ya.to_value(rm), "lo": min(a, b), "hi": max(a, b), "px": [pc, rm],
                    "px_lo": lo_r, "px_hi": hi_r,
                    "note": f"median of {rows.size} px of the curve's colour in columns {c0}-{c1 - 1}, rows {r10:.0f}-{r90:.0f} (10th-90th percentile); "
                            + K._note(info)})
    return out
