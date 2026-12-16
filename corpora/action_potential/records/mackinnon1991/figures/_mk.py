"""Shared reading code for the figures of mackinnon1991 (Nature 1991, a scan reproduced at
about 300 dpi and rendered here at 1200 dpi, so each scan pixel is a block of about 4 x 4).

Axes. An axis line is the row (column) with the most dark pixels inside a caller-given band;
its centre is the middle of the run of neighbouring rows (columns) that are at least 60% as
dark. Ticks are short marks that leave the axis line: along the x axis, columns where ink
reaches at least 60% of `reach` px beyond the line's edge (above, below or both, as asked),
grouped into runs; along the y axis likewise with rows. The detected ticks are matched to the
printed tick labels: the caller gives each label with a rough pixel position (from looking at
the figure) only to say which detected tick carries it; the position used is the detected one.
Value = a + b * position is then fitted by least squares (boxgraph.digitize.Axis), and the
misfit is its largest residual in pixels.

Markers. Filled markers (disks, squares) are the connected parts of the dark mask that remain
after a morphological opening with a square of side `open_px` (about half the marker), which
removes curves, error-bar stems and letters; a marker's centre is the centroid of its part.
Open markers (rings, square outlines) are local maxima of a template score: the share of dark
pixels on the outline minus the share inside, at the size measured on the image; a line
through the marker darkens only a few outline pixels and scores low.

Error bars. From just outside a marker's edge the bar is followed along its own column
(+- 5 px) away from the marker, bridging gaps of up to `gap` px (dotted bars); a row with ink
on one side only (a crossing curve) is not taken for the bar (see bar_end); the last dark row
is the bar end.
A bar end not seen beyond the marker is reported at the marker's edge (the bar is at most the
marker), and the note says so.

Intervals. A marker value's 95% interval is its centring uncertainty (a quarter of its size for
an isolated marker, half for one touching another) plus the y calibration misfit; a curve's is
its half-thickness in that column plus half a pixel plus the misfits (the x misfit times the
local slope). Bar ends are given +- (2 px + misfit) as their outer ends.
"""

import numpy as np
from scipy import ndimage as ndi

from boxgraph import digitize as D


def gray(img):
    return np.asarray(img, dtype=float)[..., :3].mean(axis=2)


def _run_around(s, k, frac):
    m = s[k]
    lo = hi = k
    while lo - 1 >= 0 and s[lo - 1] >= frac * m:
        lo -= 1
    while hi + 1 < len(s) and s[hi + 1] >= frac * m:
        hi += 1
    return lo, hi


def line_row(g, thr, r0, r1, c0, c1):
    """(centre, half-thickness) of the darkest horizontal line in rows r0..r1, columns c0..c1."""
    s = (g[r0:r1, c0:c1] < thr).sum(1).astype(float)
    lo, hi = _run_around(s, int(np.argmax(s)), 0.6)
    return r0 + (lo + hi + 1) / 2, (hi - lo + 1) / 2


def line_col(g, thr, c0, c1, r0, r1):
    s = (g[r0:r1, c0:c1] < thr).sum(0).astype(float)
    lo, hi = _run_around(s, int(np.argmax(s)), 0.6)
    return c0 + (lo + hi + 1) / 2, (hi - lo + 1) / 2


def _groups(flag, base, maxw=60):
    out, start = [], None
    for i, f in enumerate(list(flag) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start <= maxw:
                out.append(base + (start + i) / 2)
            start = None
    return out


def ticks_x(g, thr, row, half, c0, c1, reach, side="both"):
    """Columns of tick marks leaving the x axis line (centre `row`, half-thickness `half`)."""
    top, bot = int(row - half) - 3, int(row + half) + 3
    up = (g[top - reach:top, c0:c1] < thr).sum(0)
    dn = (g[bot:bot + reach, c0:c1] < thr).sum(0)
    need = 0.6 * reach
    if side == "up":
        f = up >= need
    elif side == "down":
        f = dn >= need
    elif side == "either":
        f = (up >= need) | (dn >= need)
    else:
        f = (up >= need) & (dn >= need)
    return _groups(f, c0)


def ticks_y(g, thr, col, half, r0, r1, reach, side="both"):
    """Rows of tick marks leaving the y axis line (centre `col`, half-thickness `half`)."""
    lft, rgt = int(col - half) - 3, int(col + half) + 3
    le = (g[r0:r1, lft - reach:lft] < thr).sum(1)
    ri = (g[r0:r1, rgt:rgt + reach] < thr).sum(1)
    need = 0.6 * reach
    if side == "left":
        f = le >= need
    elif side == "right":
        f = ri >= need
    elif side == "either":
        f = (le >= need) | (ri >= need)
    else:
        f = (le >= need) & (ri >= need)
    return _groups(f, r0)


def match(cands, labels, tol=60, optional=False):
    """labels: [(rough pixel, printed value)]. Each label takes the detected tick nearest
    its rough position (within tol px). Returns marks [(detected pixel, value)] or raises.
    With optional=True a label whose tick was not detected is left out (at least 3 needed)."""
    marks = []
    for rough, v in labels:
        near = [c for c in cands if abs(c - rough) <= tol]
        if not near:
            if optional:
                continue
            raise D.CalibrationError(f"no tick found near pixel {rough} for the label {v}")
        marks.append((min(near, key=lambda c: abs(c - rough)), v))
    if len(marks) < 3:
        raise D.CalibrationError("fewer than three ticks matched to labels")
    return marks


def axis(marks):
    return D.Axis("linear", marks)


def misfit(ax):
    return max(ax.residual_px, 0.5)


def filled(g, thr, box, open_px, amin, amax):
    """Filled markers inside box (c0, r0, c1, r1): list of dicts with centre (col, row),
    width, height, and the opened part's area."""
    c0, r0, c1, r1 = box
    d = g[r0:r1, c0:c1] < thr
    o = ndi.binary_opening(d, structure=np.ones((open_px, open_px), bool))
    lab, n = ndi.label(o)
    out = []
    for k in range(1, n + 1):
        rr, cc = np.nonzero(lab == k)
        a = len(rr)
        if not (amin <= a <= amax):
            continue
        out.append({"col": c0 + cc.mean() + 0.5, "row": r0 + rr.mean() + 0.5,
                    "w": cc.max() - cc.min() + 1, "h": rr.max() - rr.min() + 1, "area": a})
    return sorted(out, key=lambda m: m["col"])


def _outline_kernel(shape, size, width):
    R = size / 2
    n = int(np.ceil(R + width + 2))
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype(float)
    if shape == "ring":
        r = np.hypot(xx, yy)
    else:
        r = np.maximum(np.abs(xx), np.abs(yy))
    edge = (np.abs(r - R) <= width / 2).astype(float)
    inner = (r <= R - width).astype(float)
    return edge / edge.sum(), inner / inner.sum()


def open_markers(g, thr, box, shape, size, width, min_score, min_sep=None):
    """Open markers (shape 'ring' or 'square') of outline diameter `size` px and stroke
    `width` px inside box. Returns dicts with centre and score, by column."""
    c0, r0, c1, r1 = box
    d = (g[r0:r1, c0:c1] < thr).astype(float)
    ke, ki = _outline_kernel(shape, size, width)
    sc = ndi.correlate(d, ke, mode="constant") - ndi.correlate(d, ki, mode="constant")
    sep = int(min_sep or size)
    mx = ndi.maximum_filter(sc, size=sep)
    pk = np.nonzero((sc == mx) & (sc >= min_score))
    out = []
    for r, c in zip(*pk):
        # score-weighted centroid near the peak
        rs, re = max(r - 3, 0), min(r + 4, sc.shape[0])
        cs, ce = max(c - 3, 0), min(c + 4, sc.shape[1])
        w = np.clip(sc[rs:re, cs:ce] - 0.5 * sc[r, c], 0, None)
        yy, xx = np.mgrid[rs:re, cs:ce]
        out.append({"col": c0 + (xx * w).sum() / w.sum() + 0.5, "row": r0 + (yy * w).sum() / w.sum() + 0.5,
                    "score": float(sc[r, c]), "w": size, "h": size})
    return sorted(out, key=lambda m: m["col"])


def best_open(g, thr, rough, win, shape, size, width, min_score=0.25):
    """The best-scoring open marker within +- win px of a rough position (col, row) given by
    the caller to say which marker is meant; None if nothing scores at least min_score."""
    c, r = rough
    box = (int(c - win - size), int(r - win - size), int(c + win + size), int(r + win + size))
    cands = [m for m in open_markers(g, thr, box, shape, size, width, min_score, min_sep=9)
             if abs(m["col"] - c) <= win and abs(m["row"] - r) <= win]
    return max(cands, key=lambda m: m["score"]) if cands else None


def bar_end(g, thr, col, start, step, gap=20, side_clear=True, limit=600):
    """Follow a vertical error bar from row `start` (just outside the marker edge) in
    direction step (-1 up, +1 down). Returns the row of its last dark pixel (continuous
    centre), or None if no ink is found. A row counts when ink is within +- 5 px of the
    column and either none or both of the windows 8-13 px to its sides are dark (a stem, or a
    cap centred on it); ink on one side only (a crossing curve) is skipped as a gap. Where the
    scan lost a thin stem, a cap alone within `gap` px still ends the bar."""
    c = int(col)
    H = g.shape[0]
    last, miss, r = None, 0, int(start)
    n = 0
    while 0 <= r < H and miss <= gap and n < limit:
        core = (g[r, c - 5:c + 6] < thr).any()
        clear = True
        if side_clear:
            left, right = (g[r, c - 13:c - 7] < thr).any(), (g[r, c + 8:c + 14] < thr).any()
            clear = (not left and not right) or (left and right)  # a stem, or a cap centred on it
        if core and clear:
            last, miss = r, 0
        else:
            miss += 1
        r += step
        n += 1
    return None if last is None else last + 0.5


def point_row(xa, ya, m, crowded=False, note=""):
    """A reading for a marker m (dict with col, row, w, h)."""
    u = (0.5 if crowded else 0.25) * m["h"] / 2 + misfit(ya)
    y = ya.to_value(m["row"])
    a, b = ya.to_value(m["row"] - u), ya.to_value(m["row"] + u)
    x = xa.to_value(m["col"])
    ux = (0.5 if crowded else 0.25) * m["w"] / 2 + misfit(xa)
    xlo, xhi = sorted((xa.to_value(m["col"] - ux), xa.to_value(m["col"] + ux)))
    txt = f"marker centre at column {m['col']:.0f}, row {m['row']:.0f}; x interval {xlo:.3g} to {xhi:.3g}"
    return {"x": float(x), "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
            "px": [float(m["col"]), float(m["row"])], "px_lo": float(m["row"] - u), "px_hi": float(m["row"] + u),
            "note": (note + "; " if note else "") + txt}


def add_bars(rd, g, thr, xa, ya, m, gap=20, skip=10):
    """Read the error bar through marker m and add bar_lo/bar_hi (+outer) to reading rd.
    The search starts `skip` px outside the marker's edge (past an outline's stroke)."""
    top_edge = m["row"] - m["h"] / 2
    bot_edge = m["row"] + m["h"] / 2
    up = bar_end(g, thr, m["col"], top_edge - skip, -1, gap)
    dn = bar_end(g, thr, m["col"], bot_edge + skip, +1, gap)
    notes = []
    if up is None or up > top_edge - 4:
        up = top_edge
        notes.append("upper bar end not seen beyond the marker: at most the marker's edge")
    if dn is None or dn < bot_edge + 4:
        dn = bot_edge
        notes.append("lower bar end not seen beyond the marker: at most the marker's edge")
    e = 2 + misfit(ya)
    hi, lo = ya.to_value(up), ya.to_value(dn)
    hi_o, lo_o = ya.to_value(up - e), ya.to_value(dn + e)
    rd.update({"bar_lo": float(min(lo, hi)), "bar_hi": float(max(lo, hi)),
               "bar_lo_outer": float(min(lo_o, hi_o)), "bar_hi_outer": float(max(lo_o, hi_o))})
    rd["note"] += f"; bar ends at rows {up:.0f} and {dn:.0f}" + ("; " + "; ".join(notes) if notes else "")
    return rd


def curve_mask(g, thr, box, bridge=15, erase=()):
    """Dark mask inside box with horizontal gaps up to `bridge` px closed (dashed curves);
    `erase` lists (c0, r0, c1, r1) regions (labels, markers) to blank first."""
    d = g < thr
    m = np.zeros_like(d)
    c0, r0, c1, r1 = box
    m[r0:r1, c0:c1] = d[r0:r1, c0:c1]
    for e0, f0, e1, f1 in erase:
        m[f0:f1, e0:e1] = False
    if bridge:
        m = ndi.binary_closing(m, structure=np.ones((1, bridge), bool))
    return m


def read_traced(mask, xa, ya, at, seeds, max_gap=40, kill=(), interp=60):
    """Trace the curve through each seed (col, row) on mask (one seed per stretch of a broken
    curve; the traces are joined) and read it at the x values `at`. A column in a dash gap is
    interpolated linearly between the traced columns on either side, if both are within
    `interp` px, with 2 px added to its interval. Columns inside `kill` ranges [(c0, c1)] are
    read as not found."""
    if isinstance(seeds[0], (int, float)):
        seeds = [seeds]
    path = {}
    for s in seeds:
        near = [(abs(dc), int(s[0]) + dc, r) for dc in range(-12, 13)
                for r, _ in D._column_center(mask, int(s[0]) + dc) if abs(r - s[1]) <= 40]
        if not near:  # no ink of the curve near this seed: do not let the trace jump elsewhere
            continue
        _, sc, sr = min(near)
        for c, v in D.trace(mask, (sc + 0.5, sr), max_gap=max_gap).items():
            path.setdefault(c, v)
    out = []
    for xv in at:
        pc = xa.to_pixel(xv)
        col = int(np.floor(pc))
        extra, how = 0.0, ""
        if col not in path and not any(a <= col <= b for a, b in kill):
            left = [c for c in path if col - interp <= c < col]
            right = [c for c in path if col < c <= col + interp]
            if left and right:
                a, b = max(left), min(right)
                t = (col - a) / (b - a)
                ca, cb = path[a], path[b]
                path[col] = (ca[0] + t * (cb[0] - ca[0]), max(ca[1], cb[1]), ca[2] or cb[2])
                extra, how = 2.0, f"; in a gap of the line, interpolated between columns {a} and {b}"
        if col not in path or any(a <= col <= b for a, b in kill):
            out.append({"x": xv, "y": None, "note": "the traced curve does not reach this x, or a marker covers it"})
            continue
        centre, half, amb = path[col]
        half = half + extra
        nb = [path[k][0] for k in (col - 3, col + 3) if k in path]
        slope = (nb[-1] - nb[0]) / 6 if len(nb) == 2 else 0.0
        h = half + 0.5 + abs(slope) * (abs(pc - (col + 0.5)) + misfit(xa)) + misfit(ya)
        y = ya.to_value(centre)
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        note = f"curve centre at row {centre:.1f}, half-thickness {half:.1f} px" + how
        if amb:
            note += "; ambiguous: merged with another mark here, interval covers it"
        out.append({"x": xv, "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
                    "px": [float(pc), float(centre)], "px_lo": float(centre - h), "px_hi": float(centre + h),
                    "note": note})
    return out
