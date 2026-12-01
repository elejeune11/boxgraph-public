"""Shared reading code for the bar charts and histograms of Oria et al. 2017 (Figs. 1c, 4c, 4f; Extended
Data Figs. 1c, 2b, 3d, 5c, 6c, 6d). Everything returned is found in the rendered crop; what is typed in
is the printed tick labels, each series' fill colour, and (for bars) the x value or index each bar
stands for, in the order the bars appear left to right.

Axes
- The y axis is the leftmost long thin (< 30 px) vertical line of dark ink; the x axis the lowest long
  horizontal one. Tick marks are short dark runs outside the axis line (left of the y axis, below the
  x axis); the printed labels are matched to them in order and a straight line is fitted. Its largest
  residual (px) is the misfit, carried into every interval.
Bars
- A bar is a run of at least `min_width` columns holding its fill colour just above the x axis. Its
  top is found by walking up each interior column (away from the error-bar stem) through fill and any
  non-white ink; when the bar has an outline (non-white, not fill), the value is the centre of the top stroke (the stroke of a
  dark-filled bar is taken from the outlined bars of the same panel). The interval is the half
  stroke + 1 px + misfit, widened by the spread of the tops over the bar.
- The error bar is the stem rising from the bar top near its centre (dark ink or the fill colour),
  followed upward over gaps of at most 3 rows; its end is the centre of the cap. The lower half is
  hidden inside the bar and taken as the mirror of the upper (SEM bars are drawn symmetric). A bar
  whose cap is not seen above it is reported as at most the bar's top stroke.
Histograms
- Filled bins (`filled_bins`): per column, the highest fill-coloured row of the run standing on the
  axis (searched up to 30 px above the axis line, past a thin bin of the other series drawn along it;
  dark outline strokes of the other series, and up to 8 px of anti-aliasing beside them, are passed
  through). Bin edges are where the fill
  starts or ends and where its height steps by more than 3 px. The bins are the regular lattice of the
  outlined series' sides in the same panel (both series are binned alike: the median residual of the
  fill's own edges against the lattice is reported in the note), so equal neighbouring bins are still
  split. A bin's top is the median height
  over its middle 60%, skipping columns without fill (the dark sides of the other series); bins with
  fill over less than 30% of their width are not bins of this series.
- Outlined bins (`outlined_bins`): the dark sides standing on the axis; between two sides at most 1.5
  bin widths apart, the bin top is the highest dark stroke across the interior that lies no higher than
  the lower of the two sides (sides are shared with taller neighbours). A legend box does not stand on
  the axis and is never read. A bin whose top merges with the axis line is read from the top of the
  merged run, less the axis thickness.
- x of a bin is its centre column through the x axis calibration, rounded to a whole axis unit (the
  centre is known to about 0.1 unit; rounding lets two histograms of the same bins be compared);
  y its top. Interval: half stroke + 1 px
  + misfit + half the spread of the top over the bin.
"""
import numpy as np


def runs(idx):
    idx = np.asarray(idx)
    if len(idx) == 0:
        return []
    cuts = np.nonzero(np.diff(idx) > 1)[0] + 1
    return [(int(g[0]), int(g[-1])) for g in np.split(idx, cuts)]


def _f(img):
    return np.asarray(img)[..., :3].astype(float)


def dark(img, thr=110.0):
    f = _f(img)
    return (f.mean(axis=2) < thr) & ((f.max(axis=2) - f.min(axis=2)) < 80)


def near(img, rgb, tol):
    return np.sqrt(((_f(img) - np.array(rgb, float)) ** 2).sum(axis=2)) < tol


def _longest(v):
    if not v.any():
        return 0, -1, -1
    p = np.concatenate([[0], v.astype(np.int8), [0]])
    d = np.diff(p)
    s, e = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]
    k = int(np.argmax(e - s))
    return int(e[k] - s[k]), int(s[k]), int(e[k] - 1)


def hlines(mask, min_len):
    hit = {}
    for r in range(mask.shape[0]):
        n, a, b = _longest(mask[r])
        if n >= min_len:
            hit[r] = (a, b)
    out = []
    for r0, r1 in runs(sorted(hit)):
        out.append((r0, r1, int(np.median([hit[r][0] for r in range(r0, r1 + 1)])),
                    int(np.median([hit[r][1] for r in range(r0, r1 + 1)]))))
    return out


class Axis:
    def __init__(self, px, values, what=""):
        px = np.asarray(px, float)
        v = np.asarray(values, float)
        if len(px) != len(v) or len(px) < 2:
            raise ValueError(f"axis {what}: {len(px)} marks for {len(v)} labels: {list(np.round(px, 1))}")
        self.slope, self.icpt = np.polyfit(v, px, 1)
        self.misfit = float(np.max(np.abs(np.polyval([self.slope, self.icpt], v) - px))) if len(px) > 2 else 0.5

    def to_px(self, v):
        return self.icpt + self.slope * v

    def to_val(self, p):
        return float((p - self.icpt) / self.slope)


def _ticks(m, line, side, min_len=10, max_len=90, max_thick=24):
    """Ticks off a line (a0, a1, s0, s1) of mask m (rows = across the line): side +1 below / -1 above."""
    a0, a1, s0, s1 = line
    lens = {}
    for c in range(max(s0 - 30, 0), min(s1 + 31, m.shape[1])):
        r = (a1 + 1) if side > 0 else (a0 - 1)
        n = 0
        while 0 <= r < m.shape[0] and m[r, c]:
            n += 1
            r += side
        if min_len <= n <= max_len:
            lens[c] = n
    return [(a + b) / 2.0 for a, b in runs(sorted(lens)) if b - a + 1 <= max_thick]


def frame(img, yticks, xticks=None):
    ink = dark(img)
    H, W = ink.shape
    vs = [v for v in hlines(ink.T, int(0.3 * H)) if v[1] - v[0] < 30]
    hs = hlines(ink, int(0.35 * W))
    yl = min(vs, key=lambda v: v[0])
    xl = max(hs, key=lambda h: h[1])
    ty = sorted(_ticks(ink.T, yl, -1), reverse=True)
    ty = [t for t in ty if t <= xl[1] + 6]
    yax = Axis(ty, yticks, what="y")
    xax = None
    if xticks is not None:
        tx = sorted(t for t in _ticks(ink, (xl[0], xl[1], yl[0], W - 31), +1) if t >= yl[0] - 6)
        xax = Axis(tx[:len(xticks)], xticks, what="x")
    return ink, yl, xl, yax, xax


# ------------------------------------------------------------------ bars

def _cap(mask, col, end_row, stem_w):
    wide = []
    for r in range(end_row, end_row + max(4 * stem_w, 16)):
        line = mask[r]
        a = b = int(round(col))
        if not line[a]:
            continue
        while a > 0 and line[a - 1]:
            a -= 1
        while b < len(line) - 1 and line[b + 1]:
            b += 1
        if b - a + 1 >= 2.5 * stem_w:
            wide.append(r)
    if not wide:
        return float(end_row), 1.5
    g = runs(sorted(wide))[0]
    return (g[0] + g[1]) / 2.0, (g[1] - g[0] + 1) / 2.0


def bar_panel(image, yticks, specs, min_width=40):
    """specs: [{'rgb', 'tol', 'x', 'n', 'ref'}] - the n-th bar (0-based, left to right) of that fill
    colour; 'ref': true marks a bar of another series read only for its outline stroke."""
    img = np.asarray(image)[..., :3]
    _, yl, xl, yax, _ = frame(img, yticks)
    # outlines of a scanned bar are often dark red or grey, not black: any ink that is not white
    ink = _f(img).min(axis=2) < 170
    base = xl[0]
    found = []
    for s in specs:
        fill = near(img, s["rgb"], s["tol"])
        fill[:, :yl[1] + 6] = False
        cols = np.nonzero(fill[base - 14:base - 4, :].mean(axis=0) > 0.6)[0]
        rs = [(a, b) for a, b in runs(cols) if b - a + 1 >= min_width]
        a, b = rs[s.get("n", 0)]
        found.append((s, fill, a, b))
    # top of each bar
    tops = []
    for s, fill, a, b in found:
        w = b - a + 1
        cb = (a + b) / 2.0
        allowed = fill | ink
        tt, ns = [], []
        for c in range(int(a + 0.1 * w), int(b - 0.1 * w) + 1):
            if abs(c - cb) <= 0.15 * w:
                continue
            r = base - 6
            while r > 0 and allowed[r - 1, c]:
                r -= 1
            tt.append(r)
            n = 0
            while ink[r + n, c] and not fill[r + n, c] and n < 30:
                n += 1
            ns.append(n)
        dark_fill = bool(dark(np.array(s["rgb"], np.uint8)[None, None, :])[0, 0])
        tops.append((float(np.median(tt)), float(np.percentile(tt, 90) - np.percentile(tt, 10)),
                     float(np.median(ns)), dark_fill))
    strokes = [n for _, _, n, df in tops if not df and n >= 2]
    stroke_panel = float(np.median(strokes)) if strokes else 0.0
    out = []
    for (s, fill, a, b), (t, spread, n, dark_fill) in zip(found, tops):
        if s.get("ref"):
            continue          # a bar of another series, read only for the outline stroke
        w = b - a + 1
        cb = (a + b) / 2.0
        stroke = stroke_panel if dark_fill else (n if n >= 2 else 0.0)
        edge = t + stroke / 2.0
        prec = stroke / 2.0 + 1.0 + yax.misfit + spread / 2.0
        r = {"x": float(s["x"]), "y": yax.to_val(edge), "lo": yax.to_val(edge + prec), "hi": yax.to_val(edge - prec),
             "px": [cb, edge], "px_lo": edge - prec, "px_hi": edge + prec}
        notes = [f"bar columns {a}-{b}, top stroke {stroke:.0f} px, y misfit {yax.misfit:.1f} px"]
        stem = ink | fill
        ti = int(round(t))
        # the stem: a narrow vertical run above the top, near the centre
        sc, sw = None, 0
        sub = stem[max(ti - 22, 0):max(ti - 3, 1), int(cb - 0.3 * w):int(cb + 0.3 * w) + 1]
        if sub.size:
            prof = sub.mean(axis=0)
            idx = np.nonzero(prof > 0.6)[0]
            if len(idx):
                ra, rb = min(runs(idx), key=lambda ab: abs((ab[0] + ab[1]) / 2 - 0.3 * w))
                if rb - ra + 1 <= 0.3 * w:
                    sc, sw = int(cb - 0.3 * w) + (ra + rb) / 2.0, rb - ra + 1
        start = ti - 2
        if sc is None:
            ci = int(round(cb))
            for rr in range(ti - 2, max(ti - 30, 0), -1):
                if stem[rr, ci - 2:ci + 3].any():
                    sc, sw, start = float(ci), 3, rr
                    notes.append("short error bar: cap just above the bar")
                    break
        if sc is None:
            up_c, up_t = t, 1.5
            notes.append("error bar not seen above the bar: at most the top stroke")
        else:
            c0, c1 = int(round(sc)) - 2, int(round(sc)) + 3
            rr, last, gap = start, start, 0
            while rr > 0:
                if stem[rr, c0:c1].any():
                    last, gap = rr, 0
                else:
                    gap += 1
                    if gap > 3:
                        break
                rr -= 1
            up_c, up_t = _cap(stem, sc, last, max(sw, 3))
            notes.append(f"error-bar cap at row {up_c:.0f}")
        lo_row = edge + (edge - up_c)
        notes.append("lower end hidden in the bar: mirror of the upper")
        m = 1.0 + yax.misfit
        r.update({"bar_hi": yax.to_val(up_c), "bar_lo": yax.to_val(lo_row),
                  "bar_hi_outer": yax.to_val(up_c - up_t - m), "bar_lo_outer": yax.to_val(lo_row + up_t + m),
                  "px_lo": min(r["px_lo"], up_c), "px_hi": max(r["px_hi"], lo_row)})
        r["note"] = "; ".join(notes)
        out.append(r)
    return out


# ------------------------------------------------------------------ histograms

def filled_bins(image, yticks, xticks, rgb, tol):
    img = np.asarray(image)[..., :3]
    ink, yl, xl, yax, xax = frame(img, yticks, xticks)
    base = xl[0]
    fill = near(img, rgb, tol)
    H, W = fill.shape
    h = np.full(W, np.nan)
    for c in range(yl[1] + 4, W):
        r = base - 1
        while r > base - 30 and not fill[r, c]:
            r -= 1       # the bin's anti-aliased foot, or a thin bin of the other series along the axis
        top = None
        gap = 0
        while r > 0 and gap <= 8:
            if fill[r, c]:
                top, gap = r, 0
            elif ink[r, c]:
                gap = 0                              # a dark stroke of the other series
            else:
                gap += 1                             # anti-aliasing between fill and a stroke
            r -= 1
        if top is not None and base - top >= 3:
            h[c] = top
    # bin edges: where the fill starts or ends, and where its height steps by more than 3 px
    # (compared across 4 columns, past anti-aliasing and the dark sides of the other series)
    ok = ~np.isnan(h)
    edges = []
    for a, b in runs(np.nonzero(ok)[0]):
        if b - a + 1 < 6:
            continue
        edges += [a - 0.5, b + 0.5]
    hv = np.where(ok, h, np.nan)
    c = yl[1] + 8
    while c < W - 4:
        if ok[c - 2] and ok[c + 2] and abs(hv[c + 2] - hv[c - 2]) > 3:
            seg = [k for k in range(c - 2, c + 3) if ok[k] and ok[k - 1] and abs(hv[k] - hv[k - 1]) > 1.5]
            edges.append(float(np.mean(seg)) - 0.5 if seg else float(c))
            c += 5
        else:
            c += 1
    edges = np.array(sorted(edges))
    # the bin lattice c0 + k w: from the sides of the outlined series standing on the axis (the two
    # series share their bins); the fill's own edges are checked against it (median residual)
    sides, wbin = _sides(ink, base, yl)
    sc = np.array([(a + b) / 2.0 for a, b in sides])
    c0 = float(np.angle(np.exp(2j * np.pi * sc / wbin).mean()) / (2 * np.pi) * wbin)
    resid = np.abs((edges - c0 + wbin / 2) % wbin - wbin / 2)
    lat_err = float(np.median(resid))
    s = float(abs(np.exp(2j * np.pi * sc / wbin).mean()))
    out = []
    k0 = int(np.floor((edges.min() - c0) / wbin)) - 1
    k1 = int(np.ceil((edges.max() - c0) / wbin)) + 1
    for k in range(k0, k1):
        ca, cb = c0 + k * wbin, c0 + (k + 1) * wbin
        lo_c, hi_c = int(np.ceil(ca + 0.2 * wbin)), int(np.floor(cb - 0.2 * wbin))
        vals = hv[max(lo_c, 0):min(hi_c, W - 1) + 1]
        vals = vals[~np.isnan(vals)]
        if len(vals) < 0.3 * wbin:
            continue                       # no fill in this bin
        edge = float(np.median(vals))
        spread = float(np.percentile(vals, 90) - np.percentile(vals, 10))
        prec = 1.0 + yax.misfit + spread / 2.0
        cx = (ca + cb) / 2.0
        out.append({"x": float(round(xax.to_val(cx))), "y": yax.to_val(edge), "lo": yax.to_val(edge + prec),
                    "hi": yax.to_val(edge - prec), "px": [cx, edge], "px_lo": edge - prec, "px_hi": edge + prec,
                    "note": f"filled bin, columns {ca:.0f}-{cb:.0f} (bin lattice from the outlined bins' sides: width "
                            f"{wbin:.1f} px, coherence {s:.2f}; median residual of the fill's own edges "
                            f"{lat_err:.1f} px); y misfit {yax.misfit:.1f} px, "
                            f"x misfit {xax.misfit:.1f} px"})
    return out


def _sides(ink, base, yl):
    """The dark vertical sides of outlined bins standing on the axis, and the bin width: the median of
    the gaps between consecutive sides near the smallest, refined by a straight-line fit of each side's
    position on its index in the lattice (wider gaps are empty stretches)."""
    sides = []
    # two windows: just above the axis, and higher up (where thin bins drawn along the axis have
    # made the first window dark across whole stretches)
    for win in (slice(base - 14, base - 3), slice(base - 42, base - 28)):
        side_cols = np.nonzero(ink[win, :].mean(axis=0) > 0.9)[0]
        side_cols = side_cols[side_cols > yl[1] + 6]
        for a, b in runs(side_cols):
            if b - a + 1 <= 24 and not any(abs((a + b) / 2 - (p + q) / 2) <= 12 for p, q in sides):
                sides.append((a, b))
    sides.sort()
    cs = np.array([(a + b) / 2.0 for a, b in sides])
    if len(cs) < 2:
        return sides, 0.0
    gaps = np.diff(cs)
    w0 = float(np.min(gaps))
    w0 = float(np.median(gaps[gaps <= 1.3 * w0]))
    # refine: each side's index on the lattice, then a straight-line fit of position on index
    k = np.round((cs - cs[0]) / w0)
    wbin = float(np.polyfit(k, cs, 1)[0])
    return sides, wbin


def outlined_bins(image, yticks, xticks):
    img = np.asarray(image)[..., :3]
    ink, yl, xl, yax, xax = frame(img, yticks, xticks)
    base, axis_bot = xl[0], xl[1]
    H, W = ink.shape
    sides, wbin = _sides(ink, base, yl)

    def height(a, b):
        r = base - 3
        while r > 0 and ink[r, a:b + 1].any():
            r -= 1
        return r + 1

    out = []
    for (a1, b1), (a2, b2) in zip(sides, sides[1:]):
        if a2 - b1 > 1.5 * wbin or a2 - b1 < 0.5 * wbin:
            continue
        lim = max(height(a1, b1), height(a2, b2))       # the lower side top (larger row)
        c0, c1 = b1 + 1, a2 - 1
        w = c1 - c0 + 1
        interior = range(int(c0 + 0.1 * w), int(c1 - 0.1 * w) + 1)
        tops, strokes = [], []
        for c in interior:
            r = lim - 4
            # the highest dark stroke at or below the lower side top
            while r < base and not ink[r, c]:
                r += 1
            n = 0
            while r + n < H and ink[r + n, c]:
                n += 1
            tops.append(r)
            strokes.append(n)
        top = float(np.median(tops))
        n = float(np.median(strokes))
        axis_th = axis_bot - base + 1
        merged = top + n >= base + 0.5 * axis_th
        if merged:
            stroke = max(n - axis_th, 0.0)
            edge = top + stroke / 2.0
            note = "top stroke merges with the axis line"
        else:
            stroke = n
            edge = top + n / 2.0
            note = "outlined bin"
        spread = float(np.percentile(tops, 90) - np.percentile(tops, 10))
        prec = stroke / 2.0 + 1.0 + yax.misfit + spread / 2.0 + (axis_th / 2.0 if merged else 0.0)
        cx = ((a1 + b1) / 2.0 + (a2 + b2) / 2.0) / 2.0
        y = yax.to_val(edge)
        out.append({"x": float(round(xax.to_val(cx))), "y": y, "lo": yax.to_val(edge + prec),
                    "hi": yax.to_val(edge - prec), "px": [cx, edge], "px_lo": edge - prec, "px_hi": edge + prec,
                    "note": f"{note}, sides at columns {(a1 + b1) / 2:.0f} and {(a2 + b2) / 2:.0f}, stroke {stroke:.0f} px; "
                            f"y misfit {yax.misfit:.1f} px, x misfit {xax.misfit:.1f} px"})
    return out
