"""Shared reader for the box charts of this paper (Figs. 4B-D, 4G, 5C-E, 5H-J, SI Figs. S11,
S21, S24-S26): per condition a box (with a line inside it), a whisker and scattered points.

What is read, from the image only:
- the panels: every long vertical dark line is a y axis; each panel's x axis is the longest
  dark row starting at it;
- the y calibration: the tick marks left of each y axis, split into long (labelled) and short
  (minor) ticks by length, matched in order to the printed labels the caller gives;
- the categories: the tick marks under each x axis, left to right;
- each box: in the category's column window, the box's left and right sides are the outermost
  columns with a long vertical run of the box colour; the box's top and bottom are where those
  runs end; the line inside the box is a row where the colour runs (nearly) unbroken from side
  to side away from the top and bottom edges.

Returned per box: y = the line inside the box; bar = the box's bottom and top (what the box
spans is not stated in any caption).  The whiskers are not read: points of the same colour lie
on them, so their caps cannot be told apart reliably.
"""
import math

import numpy as np


def _gray(im):
    return im.astype(float).mean(axis=2)


def _dark(im):
    """Dark neutral ink (axes, ticks, black marks); saturated red or blue ink is not counted."""
    f = im.astype(float)
    return (f.mean(axis=2) < 110) & (f.max(axis=2) - f.min(axis=2) < 70)


def colour_mask(im, colour):
    f = im.astype(float)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    mx, mn = f.max(axis=2), f.min(axis=2)
    if colour == "black":
        return (_gray(im) < 120) & (mx - mn < 50)
    if colour == "grey":          # pale grey outlines (boxes drawn in a lighter tone)
        return (_gray(im) < 190) & (mx - mn < 50)
    if colour == "pale":          # very pale grey outlines (Fig. 5H: grey level ~240 on white)
        return (_gray(im) < 246) & (mx - mn < 40)
    if colour == "palered":       # very pale red outlines (Fig. 5I)
        return (r - np.maximum(g, b) > 15) & (r > 120)
    if colour == "red":
        return (r - np.maximum(g, b) > 30) & (r > 120)
    if colour == "blue":
        return (b - np.maximum(r, g) > 30) & (b > 120)
    raise ValueError(colour)


def _groups(idx, gap=1):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def _run_from(line):
    """Length of the dark run that starts at the first element of a line (gap of one allowed at start)."""
    k = 0
    while k < 2 and k < len(line) and not line[k]:
        k += 1
    n = 0
    while k + n < len(line) and line[k + n]:
        n += 1
    return n


def panels(im, min_frac=0.4):
    """The y axes (left to right) as (first column, last column, top row, bottom row)."""
    d = _dark(im)
    H, W = d.shape
    cols = []
    for c in range(W):
        rows = np.nonzero(d[:, c])[0]
        if len(rows) == 0:
            continue
        best, bs, be = 0, 0, 0
        for g in _groups(rows.tolist(), gap=2):
            if g[-1] - g[0] + 1 > best:
                best, bs, be = g[-1] - g[0] + 1, g[0], g[-1]
        if best >= min_frac * H:
            cols.append((c, bs, be))
    out = []
    for g in _groups([c for c, _, _ in cols]):
        sel = [x for x in cols if x[0] in g]
        ax = (g[0], g[-1], min(s for _, s, _ in sel), max(e for _, _, e in sel))
        # a y axis has an x axis starting at its foot; a whisker (also a long vertical line) does not
        foot = max(_run_from(d[r, ax[0]:]) for r in range(max(0, ax[3] - 80), min(H, ax[3] + 15)))
        if foot >= 300:
            out.append(ax)
    return out


def calibrate(im, axis, right_limit, labels, scale="linear", tick_cap=None):
    """Calibration of one panel. `labels`: the printed y labels, bottom to top.  `tick_cap`:
    where the printed digits touch the tick marks, tick lengths are measured only up to this
    many pixels from the axis (long ticks reach it, short ones do not)."""
    d = _dark(im)
    c0, c1, top, bottom = axis
    # x axis: the longest dark row run starting within 3 columns of the y axis, near its bottom
    best = None
    # (the y axis may run on a little below the x axis: S13)
    for r in range(max(0, bottom - 80), min(d.shape[0], bottom + 15)):
        n = _run_from(d[r, c0:right_limit])
        if best is None or n > best[1]:
            best = (r, n)
    rows = [r for r in range(max(0, bottom - 80), min(d.shape[0], bottom + 15))
            if _run_from(d[r, c0:right_limit]) >= 0.9 * best[1]]
    xr0, xr1 = min(rows), max(rows)
    x_end = c0 + best[1]
    # y ticks: dark runs going left from the axis
    lens = {r: _run_from(d[r, :c0][::-1]) for r in range(max(0, top - 12), xr1 + 1)}
    # where the axis line is thicker than the columns found for it, every row has a short run:
    # measure ticks beyond that common width
    base = int(np.median(list(lens.values())))
    lens = {r: max(0, n - base) for r, n in lens.items()}
    if tick_cap:
        lens = {r: min(n, tick_cap) for r, n in lens.items()}
    # long (labelled) ticks: rows whose run reaches 70% of the longest, grouped; a group taller
    # than a tick line is not one
    # each mark: its rows reaching 70% of its own longest run (the tick line itself, without the
    # anti-aliased rows of a touching digit); a mark whose line is taller than 16 rows is not a
    # tick (a significance bar crossing the axis)
    marks = []
    for g in _groups([r for r, n in lens.items() if n >= 3]):
        top_n = max(lens[r] for r in g)
        core = [r for r in g if lens[r] >= 0.7 * top_n]
        if core[-1] - core[0] + 1 <= 16:
            marks.append(((core[0] + core[-1]) / 2 + 0.5, top_n))
    longest = max(n for _, n in marks)
    major = [p for p, n in marks if n >= 0.7 * longest]
    if len(major) != len(labels):
        # the lowest label may sit at the x axis, whose line hides its tick
        xa = (xr0 + xr1) / 2 + 0.5
        if len(major) == len(labels) - 1 and all(abs(p - xa) > 10 for p in major):
            major = sorted(major + [xa])
        else:
            raise ValueError(f"found {len(major)} major y ticks {major}, expected {len(labels)}")
    major = sorted(major, reverse=True)            # bottom to top
    vals = np.array([math.log10(v) if scale == "log10" else v for v in labels], float)
    p = np.array(major)
    b, a = np.polyfit(p, vals, 1)
    misfit = float(np.max(np.abs(p - (vals - a) / b)))
    # category ticks under the x axis
    lx = {c: _run_from(d[xr1 + 1:, c]) for c in range(c1 + 1, x_end)}
    cats = []
    for g in _groups([c for c, n in lx.items() if 3 <= n <= 60]):
        if len(g) <= 14:
            cats.append((g[0] + g[-1]) / 2 + 0.5)
    return dict(a=a, b=b, scale=scale, misfit=max(misfit, 0.5), cats=cats, x_row=xr0,
                ticks=len(major), ax_col=c1, x_end=x_end)


def to_value(cal, row):
    u = cal["a"] + cal["b"] * row
    return 10 ** u if cal["scale"] == "log10" else u


def box(im, cal, centre, half_window, colour, min_side_frac=0.25):
    """Read the box around column `centre`."""
    m = colour_mask(im, colour)
    H, W = m.shape
    c_lo, c_hi = int(max(cal["ax_col"] + 3, centre - half_window)), int(min(W, centre + half_window))
    xrow = cal["x_row"]
    # the box's horizontal lines: rows with a long run of the box colour that ends inside the
    # window on both sides (a significance bar, which runs on to the next category, does not)
    found = []
    for r in range(0, int(xrow) - 2):
        cols = np.nonzero(m[r, c_lo:c_hi])[0]
        for g in _groups(cols.tolist(), gap=6):
            s, e = g[0], g[-1]
            if e - s + 1 >= 0.6 * half_window and s > 2 and e < c_hi - c_lo - 3:
                found.append((r, s + c_lo, e + c_lo))
    if not found:
        return None, "no horizontal box lines of the box colour"
    ms, me = np.median([f[1] for f in found]), np.median([f[2] for f in found])
    found = [f for f in found if abs(f[1] - ms) <= 12 and abs(f[2] - me) <= 12]
    lc, rc = float(np.median([f[1] for f in found])), float(np.median([f[2] for f in found]))
    top_line, bot_line = min(f[0] for f in found), max(f[0] for f in found)

    def side_end(c, start, step):
        band = m[:, max(0, int(c) - 2):int(c) + 3].any(axis=1)
        r, last, miss = start, start, 0
        while 0 <= r < xrow - 2 and miss <= 2:
            if band[r]:
                last, miss = r, 0
            else:
                miss += 1
            r += step
        return last

    # the sides may run on beyond the outermost horizontal line (a box drawn without its top or
    # bottom line); the box ends where both sides end
    top = float(min(top_line, max(side_end(lc + 1, top_line, -1), side_end(rc - 1, top_line, -1))))
    bot = float(max(bot_line, min(side_end(lc + 1, bot_line, +1), side_end(rc - 1, bot_line, +1))))
    # the edge thickness: rows at the top edge where the colour spans the box
    inner = range(int(lc) + 3, int(rc) - 2)
    width = len(inner)

    def span(r):
        row = m[r, int(lc) + 3:int(rc) - 2]
        # the longest unbroken run in the row
        best = cur = 0
        for v in row:
            cur = cur + 1 if v else 0
            best = max(best, cur)
        return best

    full = [r for r in range(int(top) - 3, int(bot) + 4) if span(r) >= 0.85 * width]
    groups = _groups(full, gap=1)
    if not groups:
        return None, "no box edges spanning the box"
    # edges: the full-width rows at the ends of the side lines; a box drawn without a bottom
    # line (Fig. 4G style: sides run on below the last full-width row) has its bottom at the
    # end of its sides
    near = 12
    edge_top = groups[0] if abs(groups[0][0] - top) <= near else None
    edge_bot = groups[-1] if abs(groups[-1][-1] - bot) <= near else None
    t_edge = (edge_top[0] + edge_top[-1]) / 2 + 0.5 if edge_top else top
    b_edge = (edge_bot[0] + edge_bot[-1]) / 2 + 0.5 if edge_bot else bot
    thick = max(len(edge_top or []), len(edge_bot or []), 4)
    mids = [g for g in groups if g is not edge_top and g is not edge_bot]
    note = f"box columns {lc:.0f}-{rc:.0f}, edges at rows {t_edge:.1f}, {b_edge:.1f}"
    if edge_bot is None:
        note += " (no bottom line: the bottom is where the box's sides end)"
    if edge_top is None:
        note += " (no top line: the top is where the box's sides end)"
    # a group much thicker than a line is hatching merged with a line: not a line
    mids = [g for g in mids if len(g) <= 3 * thick]
    if len(groups) == 1 and edge_top and edge_bot:
        return None, note + "; the box is a single line"
    if not mids:
        return dict(lc=lc, rc=rc, top=t_edge, bot=b_edge, thick=thick, mid=None), \
            note + "; no line inside the box is distinct from its edges (full-width rows: " + \
            ", ".join(f"{g[0]}-{g[-1]}" for g in groups) + ")"
    if len(mids) > 1:
        note += f"; {len(mids)} lines inside the box, the one nearest the box centre taken"
    centre_row = 0.5 * (t_edge + b_edge)
    g = min(mids, key=lambda g: abs((g[0] + g[-1]) / 2 - centre_row))
    mid = (g[0] + g[-1]) / 2 + 0.5
    return dict(lc=lc, rc=rc, top=t_edge, bot=b_edge, thick=thick, mid=mid,
                mid_thick=len(g)), note


def read(im, labels, picks, scale="linear", half_window_frac=0.45, tick_cap=None):
    """`picks`: list of (panel index, category index, x value, colour).  Returns readings
    sorted by x."""
    axes = panels(im)
    cals = {}
    for pi in sorted({p[0] for p in picks}):
        right = axes[pi + 1][0] - 5 if pi + 1 < len(axes) else im.shape[1]
        lab = labels[pi] if isinstance(labels, dict) else labels  # per panel where they differ
        try:
            cals[pi] = calibrate(im, axes[pi], right, lab, scale, tick_cap)
        except ValueError as e:
            cals[pi] = str(e)
    out = []
    for pi, ci, xv, colour in picks:
        cal = cals[pi]
        if isinstance(cal, str):
            out.append({"x": xv, "y": None, "note": f"panel {pi} not calibrated: {cal}"})
            continue
        cats = cal["cats"]
        if ci >= len(cats):
            out.append({"x": xv, "y": None, "note": f"panel {pi}: only {len(cats)} category ticks found"})
            continue
        sp = (cats[1] - cats[0]) if len(cats) > 1 else 200.0
        try:
            res, note = box(im, cal, cats[ci], half_window_frac * sp, colour)
        except ValueError as e:
            res, note = None, f"box not found ({e})"
        base = f"panel {pi} ({cal['ticks']} y ticks matched, misfit {cal['misfit']:.1f} px), category {ci}"
        if res is None:
            out.append({"x": xv, "y": None, "note": base + "; " + note})
            continue
        if res["mid"] is None:
            # the line inside the box lies on its top or bottom edge, and which one cannot be
            # told: the value is somewhere in the box, so the interval is the whole box
            he = res["thick"] / 2 + 1.5 + cal["misfit"]
            mid = 0.5 * (res["top"] + res["bot"])
            ya, yb = to_value(cal, res["top"] - he), to_value(cal, res["bot"] + he)
            bt, bb = to_value(cal, res["top"]), to_value(cal, res["bot"])
            out.append({"x": xv, "y": float(to_value(cal, mid)), "lo": float(min(ya, yb)), "hi": float(max(ya, yb)),
                        "bar_lo": float(min(bt, bb)), "bar_hi": float(max(bt, bb)),
                        "bar_lo_outer": float(min(ya, yb)), "bar_hi_outer": float(max(ya, yb)),
                        "px": [0.5 * (res["lc"] + res["rc"]), mid], "px_lo": res["top"], "px_hi": res["bot"],
                        "note": base + "; " + note + "; the line inside the box coincides with its top or bottom "
                                "edge: y is the box's middle and its interval the whole box"})
            continue
        h = res["mid_thick"] / 2 + 1.5 + cal["misfit"]
        y = to_value(cal, res["mid"])
        ya, yb = to_value(cal, res["mid"] - h), to_value(cal, res["mid"] + h)
        he = res["thick"] / 2 + 1.5 + cal["misfit"]
        bt, bb = to_value(cal, res["top"]), to_value(cal, res["bot"])
        bto, bbo = to_value(cal, res["top"] - he), to_value(cal, res["bot"] + he)
        out.append({"x": xv, "y": float(y), "lo": float(min(ya, yb)), "hi": float(max(ya, yb)),
                    "bar_lo": float(min(bt, bb)), "bar_hi": float(max(bt, bb)),
                    "bar_lo_outer": float(min(bto, bbo)), "bar_hi_outer": float(max(bto, bbo)),
                    "px": [0.5 * (res["lc"] + res["rc"]), res["mid"]],
                    "px_lo": res["top"], "px_hi": res["bot"],
                    "note": base + "; " + note + "; y = the line inside the box, bar = the box's bottom and top"})
    # a box that cannot be read is left out, and every reading says which and why
    left_out = [f"x = {d['x']:g} ({d['note']})" for d in out if d.get("y") is None]
    out = [d for d in out if d.get("y") is not None]
    if left_out:
        for d in out:
            d["note"] += "; left out of this reading: " + "; ".join(left_out)
    return sorted(out, key=lambda d: d["x"])


def load():
    """Import helper for the reading files (the build loads each reading file on its own)."""
    return None
