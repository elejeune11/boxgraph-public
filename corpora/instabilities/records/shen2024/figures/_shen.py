"""Shared reading code for the shen2024 figures (MATLAB plots in a closed box frame, vector-rendered).

Everything is found in the rendered crop:
  frame:   the plot box is the outermost rectangle of long dark neutral lines (light grey grid lines
           are not dark enough to count);
  ticks:   short dark strokes pointing into the box from a frame side. Each side is read on both
           of its mirror frames (bottom and top for x, left and right for y); the caller says how
           many labelled (long) ticks lie strictly inside the box and which printed labels they
           carry, and whether a frame side carries a printed label too ('lo'/'hi');
  values:  each axis is fitted (linear or log10) to these (pixel, label) marks; the misfit is the
           largest pixel distance of a mark from the fit;
  lines:   the pixels of one colour in a window of columns around the wanted x, each column's run
           nearest the chosen curve, fitted by a quadratic in the column; dashed and dotted lines
           are read across their gaps this way;
  markers: hollow markers (squares, downward triangles) found by matching an outline template of
           the size that fits best, each read at the centre of its bounding box.
"""
import math

import numpy as np
from scipy import ndimage
from scipy.signal import fftconvolve

# ------------------------------------------------------------------ colours


def neutral(img, thr=110.0, spread=60.0):
    a = img[..., :3].astype(float)
    return (a.mean(axis=2) < thr) & (a.max(axis=2) - a.min(axis=2) < spread)


def colour(img, kind):
    a = img[..., :3].astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    if kind == "blue":
        return (b > r + 70) & (b > g + 70)
    if kind == "red":
        return (r > g + 90) & (r > b + 90)
    if kind == "magenta":
        return (r > g + 90) & (b > g + 90)
    if kind == "black":
        return neutral(img)
    raise ValueError(kind)


# ------------------------------------------------------------------ frame and axes


def _groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _longest(v, gap=0):
    """(length, start, end) of the longest run of True, bridging gaps of up to `gap` pixels
    (a curve drawn over a frame line)."""
    best = (0, 0, 0)
    idx = np.flatnonzero(v)
    if len(idx) == 0:
        return best
    start = prev = int(idx[0])
    for i in list(idx[1:]) + [None]:
        if i is None or i - prev > gap + 1:
            if prev + 1 - start > best[0]:
                best = (prev + 1 - start, start, prev + 1)
            if i is not None:
                start = int(i)
        if i is not None:
            prev = int(i)
    return best


def dark(img, thr=120.0):
    """Dark ink of any tint but blue: the frame and ticks of Fig. 6 lie under its semi-transparent
    red and blue fills, which tint them."""
    a = img[..., :3].astype(float)
    return (a.mean(axis=2) < thr) & ~((a[..., 2] - a[..., 0]) > 100)


def frame(img, thr=110.0, ink=None):
    """The plot box: rows and columns of the four frame lines (each a group of pixel lines)."""
    ink = neutral(img, thr=thr) if ink is None else ink
    H, W = ink.shape
    rows = [_longest(ink[r], gap=60) for r in range(H)]
    cols = [_longest(ink[:, c], gap=60) for c in range(W)]
    rmax = max(x[0] for x in rows)
    cmax = max(x[0] for x in cols)
    long_r = [r for r in range(H) if rows[r][0] >= 0.8 * rmax]
    long_c = [c for c in range(W) if cols[c][0] >= 0.8 * cmax]
    gr, gc = _groups(long_r), _groups(long_c)
    bottom, top = gr[-1], gr[0]
    left, right = gc[0], gc[-1]
    if bottom == top or left == right:
        raise ValueError("no closed plot frame found")
    return dict(top=top, bottom=bottom, left=left, right=right,
                r_top=(top[0] + top[-1]) / 2 + 0.5, r_bot=(bottom[0] + bottom[-1]) / 2 + 0.5,
                c_left=(left[0] + left[-1]) / 2 + 0.5, c_right=(right[0] + right[-1]) / 2 + 0.5)


def _tick_lengths(ink, fr, side, maxlen):
    """Length of the dark stroke standing on one frame side, pointing into the box, at each
    position along it."""
    if side in ("bottom", "top"):
        span = range(fr["left"][-1] + 1, fr["right"][0])
        out = {}
        for c in span:
            n = 0
            if side == "bottom":
                r = fr["bottom"][0] - 1
                while r > 0 and ink[r, c] and n < maxlen:
                    n += 1
                    r -= 1
            else:
                r = fr["top"][-1] + 1
                while r < ink.shape[0] and ink[r, c] and n < maxlen:
                    n += 1
                    r += 1
            out[c] = n
        return out
    span = range(fr["top"][-1] + 1, fr["bottom"][0])
    out = {}
    for r in span:
        n = 0
        if side == "left":
            c = fr["left"][-1] + 1
            while c < ink.shape[1] and ink[r, c] and n < maxlen:
                n += 1
                c += 1
        else:
            c = fr["right"][0] - 1
            while c > 0 and ink[r, c] and n < maxlen:
                n += 1
                c -= 1
        out[r] = n
    return out


def _major_ticks(lengths, n, margin, window=None):
    """The n longest tick strokes (thin groups of positions), sorted by position. window: (lo,
    hi) tick lengths of a long tick, when a curve meeting the frame makes longer strokes."""
    keys = sorted(lengths)
    lo, hi = keys[0] + margin, keys[-1] - margin
    on = [p for p in keys if lengths[p] >= 6 and lo <= p <= hi]
    groups = []
    for g in _groups(on):
        if len(g) <= 16:
            groups.append(((g[0] + g[-1]) / 2 + 0.5, max(lengths[p] for p in g)))
    if window is not None:
        sel = [p for p, n_ in groups if window[0] <= n_ <= window[1]]
        return (sorted(sel) if len(sel) == n and n > 0 else None), groups
    groups.sort(key=lambda t: -t[1])
    if len(groups) < n or n == 0:
        return None, groups
    top = groups[:n]
    # the n-th must be clearly longer than the next (a minor tick)
    if len(groups) > n and groups[n][1] > 0.85 * top[-1][1]:
        return None, groups
    return sorted(p for p, _ in top), groups


class Axis:
    def __init__(self, scale, marks):
        self.scale = scale
        P = np.array([m[0] for m in marks], float)
        U = np.array([self._u(m[1]) for m in marks], float)
        self.b, self.a = np.polyfit(P, U, 1)
        self.misfit = float(np.max(np.abs(P - (U - self.a) / self.b)))
        self.n = len(marks)
        self.marks = marks

    def _u(self, v):
        return math.log10(v) if self.scale == "log10" else float(v)

    def value(self, p):
        u = self.a + self.b * p
        return float(10 ** u) if self.scale == "log10" else float(u)

    def pixel(self, v):
        return float((self._u(v) - self.a) / self.b)


def calibrate(img, x, y, tinted=False, sides=None, thr=120.0):  # noqa: C901
    """x, y: dict(scale='linear'|'log10', ticks=[printed labels of the long ticks strictly inside
    the box, in order of increasing pixel: left to right for x, top to bottom for y],
    lo=label printed at the left (x) or bottom (y) frame line or None, hi=label at the right
    (x) or top (y) frame line or None). tinted: frame and ticks under a coloured fill (`dark`).
    sides: dict naming the one frame side to read for 'x' and/or 'y' (others: both mirrors)."""
    ink = dark(img, thr) if tinted else neutral(img)
    fr = frame(img, ink=ink)
    maxlen = int(0.06 * max(fr["c_right"] - fr["c_left"], fr["r_bot"] - fr["r_top"]))
    out = {"frame": fr}
    sides = sides or {}
    for name, spec, both in (("x", x, ("bottom", "top")), ("y", y, ("left", "right"))):
        sides_n = (sides[name],) if name in sides else both
        for_sides = sides_n
        best = None
        for side in for_sides:
            L = _tick_lengths(ink, fr, side, maxlen)
            maj, _ = _major_ticks(L, len(spec["ticks"]), margin=15, window=spec.get("window"))
            if maj is None:
                continue
            marks = list(zip(maj, spec["ticks"]))
            if name == "x":
                if spec.get("lo") is not None:
                    marks.append((fr["c_left"], spec["lo"]))
                if spec.get("hi") is not None:
                    marks.append((fr["c_right"], spec["hi"]))
            else:
                if spec.get("lo") is not None:
                    marks.append((fr["r_bot"], spec["lo"]))
                if spec.get("hi") is not None:
                    marks.append((fr["r_top"], spec["hi"]))
            ax = Axis(spec["scale"], marks)
            if best is None or ax.misfit < best[0].misfit:
                best = (ax, side)
        if best is None:
            raise ValueError(f"{name}: no frame side shows {len(spec['ticks'])} clear long ticks")
        out[name], out[name + "_side"] = best
    return out


def _grid_lines(img, fr, axis):
    """Positions of light grey grid lines inside the frame: columns (axis 'x') or rows ('y')
    where light neutral ink covers a large share of the box."""
    a = img[..., :3].astype(float)
    light = (a.mean(axis=2) > 150) & (a.mean(axis=2) < 249) & (a.max(axis=2) - a.min(axis=2) < 12)
    r0, r1 = fr["top"][-1] + 1, fr["bottom"][0]
    c0, c1 = fr["left"][-1] + 1, fr["right"][0]
    box = light[r0:r1, c0:c1]
    if axis == "x":
        frac, off = box.mean(axis=0), c0
    else:
        frac, off = box.mean(axis=1), r0
    on = np.flatnonzero(frac > 0.4)
    out = []
    for g in _groups(on):
        if len(g) <= 20 and g[0] > 20 and g[-1] < len(frac) - 20:
            w = frac[g]
            out.append(off + float(np.sum((np.array(g) + 0.5) * w) / np.sum(w)))
    return out


def calibrate_grid(img, x, y):
    """Like `calibrate`, for panels whose long and short ticks cannot be told apart (a raster
    image): the labelled values are those of the light grey grid lines inside the box (MATLAB
    draws them at the labelled ticks). x, y: dict(scale, grid=[labels of the interior grid
    lines in order of increasing pixel], lo=, hi= labels printed at the frame lines or None).
    The frame of these raster panels is dark grey (about 107 of 255): found at a lighter threshold."""
    fr = frame(img, thr=140.0)
    out = {"frame": fr}
    for name, spec in (("x", x), ("y", y)):
        g = _grid_lines(img, fr, name)
        if len(g) != len(spec["grid"]):
            raise ValueError(f"{name}: found {len(g)} grid lines, expected {len(spec['grid'])}: {g}")
        marks = list(zip(g, spec["grid"]))
        lo_px, hi_px = (fr["c_left"], fr["c_right"]) if name == "x" else (fr["r_bot"], fr["r_top"])
        if spec.get("lo") is not None:
            marks.append((lo_px, spec["lo"]))
        if spec.get("hi") is not None:
            marks.append((hi_px, spec["hi"]))
        out[name] = Axis(spec.get("scale", "linear"), marks)
        out[name + "_side"] = "grid"
    return out


def describe(cal):
    X, Y = cal["x"], cal["y"]
    return (f"x {X.n} marks ({cal['x_side']} ticks) misfit {X.misfit:.2f} px; "
            f"y {Y.n} marks ({cal['y_side']} ticks) misfit {Y.misfit:.2f} px")


# ------------------------------------------------------------------ lines


def interior(cal, mask, margin=32, exclude=()):
    """The mask inside the frame (clear of the frame lines and of inward ticks by `margin`), with
    rectangles given in axis values (x0, x1, y0, y1) removed (a legend, a label)."""
    fr, X, Y = cal["frame"], cal["x"], cal["y"]
    m = mask.copy()
    if margin is None:  # markers in a colour the frame does not have: keep those on the frame
        margin, fr = 0, dict(top=[-1], bottom=[m.shape[0]], left=[-1], right=[m.shape[1]])
    elif margin < 0:
        # keep the frame lines and a band of -margin pixels outside them (markers centred on a
        # frame line), clear of the tick labels further out
        b = -margin
        m[: max(0, fr["top"][0] - b), :] = False
        m[fr["bottom"][-1] + 1 + b:, :] = False
        m[:, : max(0, fr["left"][0] - b)] = False
        m[:, fr["right"][-1] + 1 + b:] = False
        margin = None
    if margin is None:
        for x0, x1, y0, y1 in exclude:
            c0, c1 = sorted((X.pixel(x0), X.pixel(x1)))
            r0, r1 = sorted((Y.pixel(y0), Y.pixel(y1)))
            m[max(0, int(r0)):int(r1) + 1, max(0, int(c0)):int(c1) + 1] = False
        return m
    m[: fr["top"][-1] + 1 + margin, :] = False
    m[fr["bottom"][0] - margin:, :] = False
    m[:, : fr["left"][-1] + 1 + margin] = False
    m[:, fr["right"][0] - margin:] = False
    for x0, x1, y0, y1 in exclude:
        c0, c1 = sorted((X.pixel(x0), X.pixel(x1)))
        r0, r1 = sorted((Y.pixel(y0), Y.pixel(y1)))
        m[max(0, int(r0)):int(r1) + 1, max(0, int(c0)):int(c1) + 1] = False
    return m


def runs_in(m, c):
    if c < 0 or c >= m.shape[1]:
        return []
    return [((g[0] + g[-1]) / 2 + 0.5, len(g)) for g in _groups(np.flatnonzero(m[:, c]))]


def read_line(img, cal, at, mask, window=40, choose="only", lw=None, note="", y_range=None,
              min_cols=6):
    """Read one line (solid, dashed or dotted) of `mask` at each x of `at`.
    choose: which run when a column holds several: 'only' (not read), 'top', 'bottom', or a
    function (runs as (row, length), Y) -> index. y_range: (ymin, ymax) of values to look in."""
    X, Y = cal["x"], cal["y"]
    m = mask
    if y_range is not None:
        m = m.copy()
        a, b = sorted((Y.pixel(y_range[0]), Y.pixel(y_range[1])))
        m[: max(0, int(a)), :] = False
        m[int(b) + 1:, :] = False
    out = []
    base = describe(cal) + (f"; {note}" if note else "")
    for x in at:
        c = X.pixel(x)
        ci = int(round(c))
        # the reference run: in the nearest column of the window that has any
        ref = None
        for d in sorted(range(-window, window + 1), key=abs):
            rs = runs_in(m, ci + d)
            if not rs:
                continue
            if len(rs) == 1:
                k = 0
            elif choose == "top":
                k = 0
            elif choose == "bottom":
                k = len(rs) - 1
            elif callable(choose):
                k = choose(rs, Y)
            else:
                k = None
            if k is None:
                ref = "ambiguous"
            else:
                ref = rs[k][0]
            break
        if ref is None or ref == "ambiguous":
            why = "no ink of this line near here" if ref is None else "several runs: curve not separable here"
            out.append({"x": x, "y": None, "note": why + "; " + base})
            continue
        # follow it through the window, outwards from the reference column
        pts = {}
        for step in (1, -1):
            prev = ref
            for d in range(0 if step == 1 else -1, step * (window + 1), step):
                rs = runs_in(m, ci + d)
                if not rs:
                    continue
                q = min(rs, key=lambda t: abs(t[0] - prev))
                if abs(q[0] - prev) > 25 + abs(d) * 0.0 + q[1]:
                    continue
                pts[ci + d] = q
                prev = q[0]
        if len(pts) < min_cols:
            out.append({"x": x, "y": None, "note": f"only {len(pts)} columns of the line near here; " + base})
            continue
        cs = np.array(sorted(pts), float) + 0.5
        rs = np.array([pts[k][0] for k in sorted(pts)])
        ln = np.array([pts[k][1] for k in sorted(pts)])
        deg = 2 if len(cs) >= 12 else 1
        p = np.polyfit(cs, rs, deg)
        cen = float(np.polyval(p, c))
        resid = float(np.sqrt(np.mean((np.polyval(p, cs) - rs) ** 2)))
        slope = float(np.polyval(np.polyder(p), c))
        width = lw if lw is not None else float(np.median(ln)) / math.sqrt(1 + slope * slope)
        err = max(1.5, 0.5 * width) + 2 * resid + max(Y.misfit, 0.5) + abs(slope) * max(X.misfit, 0.5)
        if not (cs.min() - 2 <= c <= cs.max() + 2):
            err += abs(slope) * min(abs(c - cs.min()), abs(c - cs.max()))
        lo, hi = Y.value(cen + err), Y.value(cen - err)
        out.append({"x": x, "y": Y.value(cen), "lo": min(lo, hi), "hi": max(lo, hi), "px": [c, cen],
                    "px_lo": cen - err, "px_hi": cen + err,
                    "note": f"{len(cs)} columns fitted, residual {resid:.2f} px, slope {slope:.2f}; " + base})
    return out


# ------------------------------------------------------------------ markers


def _outline(shape, s, t):
    """An outline template of size s (pixels) and line width t: 'square' or 'tri_down'."""
    n = int(round(s)) + 2 * int(t) + 4
    yy, xx = np.mgrid[0:n, 0:n] + 0.5
    c = n / 2.0
    h = s / 2.0
    if shape == "square":
        inside = (np.abs(xx - c) <= h + t / 2) & (np.abs(yy - c) <= h + t / 2)
        core = (np.abs(xx - c) < h - t / 2) & (np.abs(yy - c) < h - t / 2)
        return (inside & ~core).astype(float)
    if shape == "circle":
        rr = np.hypot(xx - c, yy - c)
        return ((rr <= h + t / 2) & (rr >= h - t / 2)).astype(float)
    if shape == "tri_down":
        # vertices (c-h, c-h), (c+h, c-h), (c, c+h): top edge horizontal, apex down
        def inside_tri(off):
            top = yy >= c - h - off
            # sides: |x - c| <= (c + h - y) / 2
            side = np.abs(xx - c) <= (c + h + 2 * off - yy) / 2.0
            return top & side

        return (inside_tri(t / 2) & ~inside_tri(-t / 2)).astype(float)
    raise ValueError(shape)


def find_markers(mask, shape, sizes, t, thr=0.7, nms=0.4, strong=0.8):
    """Centres (col, row) of outline markers in `mask`: the template size that gives the
    strongest matches is kept; peaks above thr (fraction of the outline covered) are markers."""
    m = mask.astype(float)
    best = None
    for s in sizes:
        T = _outline(shape, s, t)
        score = fftconvolve(m, T[::-1, ::-1], mode="same") / T.sum()
        top = float(np.percentile(score[score > 0.3], 99)) if (score > 0.3).any() else 0.0
        if best is None or top > best[0]:
            best = (top, s, score)
    _, s, score = best
    pk = (score == ndimage.maximum_filter(score, size=max(3, int(0.5 * s)))) & (score >= thr)
    lab, n = ndimage.label(pk)
    cents = ndimage.center_of_mass(pk, lab, range(1, n + 1))
    cand = sorted(((float(score[int(r), int(c)]), c + 0.5, r + 0.5) for r, c in cents), reverse=True)
    out = []
    for sc, c, r in cand:
        # one marker per place: the best match within 0.4 of a marker size; a weak match (below
        # `strong`) also gives way to a better one within `nms` of a size (a phantom outline made
        # of the sides of overlapping markers)
        lim = 0.4 * s if sc >= strong else max(nms, 0.4) * s
        if all(math.hypot(c - q[0], r - q[1]) > lim for q in out):
            # a weak match between two better ones, each within 1.1 sizes, is made of their sides
            if sc < strong and sum(math.hypot(c - q[0], r - q[1]) < 1.1 * s for q in out) >= 2:
                continue
            out.append((c, r, sc))
    return out, s


def read_markers(img, cal, mask, shape, sizes, t=4, thr=0.7, note="", region=None, nms=0.4,
                 off_frame=False):
    """Hollow markers of one shape in `mask` (already restricted with `interior`), sorted by x,
    each at the centre of its outline. region: (x0, x1, y0, y1) in values to keep.
    off_frame: the frame lines are in the mask; a match centred between 0.2 and 0.75 of a marker
    size inside a frame line, with a weak match (below 0.8), leans on that line (and a tick) and
    is not a marker (a marker on the frame is centred on it)."""
    X, Y = cal["x"], cal["y"]
    fr = cal["frame"]
    pts, s = find_markers(mask, shape, sizes, t, thr, nms)
    out = []
    for c, r, sc in sorted(pts):
        if off_frame:
            d = [c - fr["c_left"], fr["c_right"] - c, r - fr["r_top"], fr["r_bot"] - r]
            if sc < 0.8 and any(0.2 * s < v < 0.75 * s for v in d):
                continue
        x, y = X.value(c), Y.value(r)
        if region is not None and not (region[0] <= x <= region[1] and region[2] <= y <= region[3]):
            continue
        err = 1.5 + t / 2.0 + max(Y.misfit, 0.5)
        ex = abs(X.value(c + 1.5 + t / 2 + max(X.misfit, 0.5)) - x)
        # a triangle's data point may be its box centre or its centroid (s/6 nearer its wide
        # edge): the interval covers both
        up = s / 6.0 if shape == "tri_down" else 0.0
        lo, hi = Y.value(r + err), Y.value(r - err - up)
        out.append({"x": x, "y": y, "lo": min(lo, hi), "hi": max(lo, hi), "px": [c, r],
                    "px_lo": r - err - up, "px_hi": r + err,
                    "note": (f"{shape} marker of {s:.0f} px, outline match {sc:.2f}, centre of its box"
                             + (" (interval reaches its centroid)" if up else "") + "; "
                             f"x +-{ex:.3g}; " + describe(cal) + (f"; {note}" if note else ""))})
    return out


# ------------------------------------------------------------------ panels
# The printed labels of each panel, matched to its long ticks (see `calibrate`). Fig. 3: log x
# axis with long ticks at the labels 2.5, 5, 10, 25 and short ones between them; panel (a) has
# 50 at the right frame and no label at the left frame (it is not 1: it lies 0.38 decade below
# 2.5); panel (b) has 1 at the left frame and 50 at the right one.
PANELS = {
    "3a": dict(x=dict(scale="log10", ticks=[2.5, 5, 10, 25], hi=50),
               y=dict(scale="linear", ticks=[0.4, 0.3, 0.2, 0.1], lo=0.0, hi=0.5)),
    "3b": dict(x=dict(scale="log10", ticks=[2.5, 5, 10, 25], lo=1, hi=50),
               y=dict(scale="linear", ticks=[50, 40, 30, 20, 10], lo=0.0, hi=60)),
}

# the legend box of Fig. 3(a), in axis values (x0, x1, y0, y1): kept out of every reading
LEGEND_3A = (1.9, 60, 0.35, 0.6)


# Fig. 4 (a raster image): the labelled values of the interior grid lines, and the labels printed
# at the frame lines. Rows: (a) mu_f/mu_s = 2.5, (b) 10, (c) 50; columns: (1) film strain,
# (2) substrate strain, (3) 1/L_bar_cr. In row (a) the right frame (2.5) carries no label, and
# in column 3 the bottom frame carries none.
_X4 = {"a": dict(grid=[1, 2], lo=0), "b": dict(grid=[2, 4, 6], lo=0, hi=8),
       "c": dict(grid=[10, 20], lo=0, hi=30)}
_Y4 = {"a1": dict(grid=[0.28, 0.26], lo=0.24, hi=0.3), "b1": dict(grid=[0.12, 0.11, 0.1], lo=0.09),
       "c1": dict(grid=[0.035, 0.03], lo=0.025, hi=0.04)}
for _r in "abc":
    _Y4[_r + "2"] = dict(grid=[0.4, 0.3, 0.2, 0.1], lo=0.0, hi=0.5)
    _Y4[_r + "3"] = dict(grid=[0.8, 0.6, 0.4, 0.2, 0.0], hi=1.0)
GRID_PANELS = {f"4{k}": dict(x=_X4[k[0]], y=v) for k, v in _Y4.items()}
# Fig. 5 (vector, with grid lines): x labels 0 (left frame), 0.5 (grid), 1 (right frame); in
# panel (c) the label 0.4 is on a grid line above the bottom frame, which carries no label, and
# the grid line at 0.55 is hidden by the legend (not used)
_X5 = dict(grid=[0.5], lo=0, hi=1)
GRID_PANELS.update({
    "5a": dict(x=_X5, y=dict(grid=[0.5, 0.45], lo=0.4, hi=0.55)),
    "5b": dict(x=_X5, y=dict(grid=[0.55, 0.5, 0.45], lo=0.4, hi=0.6)),
    "5c": dict(x=_X5, y=dict(grid=[0.5, 0.45, 0.4], hi=0.6)),
    "5d": dict(x=_X5, y=dict(grid=[0.6, 0.4], lo=0.2, hi=0.8)),
})
# the legend box of Fig. 5(c), in axis values (x0, x1, y0, y1)
LEGEND_5C = (0.0, 0.785, 0.49, 0.62)


def fig5_curve(image, at, panel):
    """Fig. 5: the black curve g_f(kh_f) (Eq. 16); the only black line inside the box, apart
    from the legend of panel (c). The curve is drawn as straight segments between computed
    points; it is read where it is drawn."""
    cal = load(image, panel)
    ex = [LEGEND_5C] if panel == "5c" else []
    m = interior(cal, colour(image, "black"), exclude=ex)
    return read_line(image, cal, at, m, note=f"black curve, panel {panel}")


def fig5_marker(image, panel, kind):
    """Fig. 5: the blue square ('Sinusoidal') or the red downward triangle ('Biot')."""
    cal = load(image, panel)
    ex = [LEGEND_5C] if panel == "5c" else []
    if kind == "square":
        m = interior(cal, colour(image, "blue"), margin=None, exclude=ex)
        return read_markers(image, cal, m, "square", sizes=range(40, 90, 3), t=10, thr=0.6,
                            note=f"blue 'Sinusoidal' square, panel {panel}")
    m = interior(cal, colour(image, "red"), margin=None, exclude=ex)
    return read_markers(image, cal, m, "tri_down", sizes=range(60, 120, 4), t=10, thr=0.6,
                        note=f"red 'Biot' triangle, panel {panel}")


# Fig. 6 (log-log, under semi-transparent fills): long ticks at the x labels 2, 5, 10, 20 (50 at
# the right frame; the left frame, about 1.1, carries no label) and at the y labels 10^1, 10^0,
# 10^-1 (10^2 at the top frame). The black curve and the FE square meet the right frame between
# 10^1 and 10^2 and make other strokes there (28 px and longer): the long ticks are taken by
# their length, 29-31 px, the same on both axes (short ticks are 14-15 px).
PANELS["6"] = dict(x=dict(scale="log10", ticks=[2, 5, 10, 20], hi=50, window=(29, 31)),
                   y=dict(scale="log10", ticks=[10, 1, 0.1], hi=100, window=(29, 31)),
                   tinted=True)
# the legend box of Fig. 6, in axis values (x0, x1, y0, y1)
LEGEND_6 = (5.5, 45, 0.57, 2.15)
# the two region labels of Fig. 6 (black text), in axis values
TEXT_6 = [(1.45, 7.3, 17, 27), (1.6, 7.0, 0.16, 0.26)]


# Fig. 7(a) (phase diagram, tinted by its fills): x = g_f, long ticks at 0.1 ... 0.5 (0 and 0.6
# at the frames); y = mu_f/mu_s on a log scale, long ticks at 25, 10, 5, 2.5 (50 at the top
# frame; the bottom frame, 1.5, carries no label)
PANELS["7a"] = dict(x=dict(scale="linear", ticks=[0.1, 0.2, 0.3, 0.4, 0.5], lo=0.0, hi=0.6),
                    y=dict(scale="log10", ticks=[25, 10, 5, 2.5], hi=50), tinted=True)


# Fig. 8 (phase diagrams under fills; (a) is a raster image, its frame and ticks are lighter):
# x = g_f on a log scale, y = g_s/g_f. (a): long ticks on the top frame at 0.2 and 0.4 (32 px;
# those at 0.3 and 0.5 are 24 px), 0.1 and 0.6 at the frames; y long ticks on the left frame at
# 1 ... 6 (28 px), 0 and 7 at the frames. (b): long tick at 0.4 on the top frame, 0.3 and 0.5 at
# the frames; y long ticks on the right frame at 0.5 ... 2 (28 px), 0 at the bottom frame.
PANELS["8a"] = dict(x=dict(scale="log10", ticks=[0.2, 0.4], lo=0.1, hi=0.6, window=(30, 34)),
                    y=dict(scale="linear", ticks=[6, 5, 4, 3, 2, 1], lo=0.0, hi=7.0, window=(26, 30)),
                    tinted=True, thr=165.0, sides={"x": "top", "y": "left"})
PANELS["8b"] = dict(x=dict(scale="log10", ticks=[0.4], lo=0.3, hi=0.5, window=(26, 30)),
                    y=dict(scale="linear", ticks=[2, 1.5, 1, 0.5], lo=0.0, window=(26, 30)),
                    tinted=True, sides={"x": "top", "y": "right"})


def regions(img):
    """The coloured regions of the phase diagrams (Figs. 7(a), 8), by their fill colours:
    'flat' light blue, 'sin' purple, 'pd' green, 'pq' yellow, 'fold' red."""
    a = img[..., :3].astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return {
        "flat": (b - r > 50) & (g - r > 35) & (b > 200),
        "sin": (b > 200) & (np.abs(r - g) < 25) & (b - r > 70),
        "pd": (g > 200) & (g - r > 60) & (g - b > 60),
        "pq": (r > 200) & (g > 200) & (b < 200) & (np.abs(r - g) < 30),
        "fold": (r > 200) & (r - g > 60) & (r - b > 60),
    }


def read_edge(img, cal, at, region, note="", rows=3):
    """The right edge of one coloured region, read along the row of each y-axis value of `at`
    (the readings' x is the vertical axis and their y the horizontal one): midway between the
    region's last pixel and the next pixel of another region, the median over +-`rows` rows.
    The interval is half that gap plus a pixel and the calibration misfit."""
    X, Y = cal["x"], cal["y"]
    fr = cal["frame"]
    R = regions(img)
    mine = R[region]
    other = np.zeros_like(mine)
    for k, v in R.items():
        if k != region:
            other |= v
    c0, c1 = int(fr["left"][-1]) + 1, int(fr["right"][0])
    out = []
    base = describe(cal) + (f"; {note}" if note else "")
    for v in at:
        r = Y.pixel(v)
        edges, gaps = [], []
        for rr in range(int(round(r)) - rows, int(round(r)) + rows + 1):
            m = np.flatnonzero(mine[rr, c0:c1])
            if len(m) == 0:
                continue
            p = c0 + int(m.max())
            o = np.flatnonzero(other[rr, p + 1:c1])
            if len(o) == 0:
                continue
            q = p + 1 + int(o[0])
            if q - p > 40:
                continue
            edges.append((p + 1 + q) / 2.0)
            gaps.append(q - p - 1)
        if len(edges) < rows:
            out.append({"x": v, "y": None, "note": f"no {region} edge on this row; " + base})
            continue
        c = float(np.median(edges))
        err = 0.5 * float(np.median(gaps)) + 1.0 + max(X.misfit, 0.5) + float(np.std(edges))
        lo, hi = X.value(c - err), X.value(c + err)
        out.append({"x": v, "y": X.value(c), "lo": min(lo, hi), "hi": max(lo, hi), "px": [c, r],
                    "note": f"right edge of the {region} region, gap {np.median(gaps):.0f} px; " + base})
    return out


def read_circles(img, cal, sizes, t, thr=0.7, note=""):
    """Hollow black circles (bifurcation points) in a phase diagram, kept on and around the frame
    lines; each reading's x is its vertical-axis value and y its horizontal-axis value."""
    X, Y = cal["x"], cal["y"]
    m = interior(cal, neutral(img), margin=-45)
    pts, s = find_markers(m, "circle", sizes, t, thr)
    out = []
    for c, r, sc in sorted(pts, key=lambda p: (-p[1], p[0])):
        err = 1.5 + t / 2 + max(X.misfit, 0.5)
        lo, hi = X.value(c - err), X.value(c + err)
        ey = abs(Y.value(r - err) - Y.value(r + err)) / 2
        out.append({"x": Y.value(r), "y": X.value(c), "lo": min(lo, hi), "hi": max(lo, hi),
                    "px": [c, r], "note": f"circle of {s:.0f} px, outline match {sc:.2f}; vertical value +-{ey:.3g}; "
                    + describe(cal) + (f"; {note}" if note else "")})
    return out


def load(img, panel):
    if panel in GRID_PANELS:
        return calibrate_grid(img, **GRID_PANELS[panel])
    return calibrate(img, **PANELS[panel])


def _fig6_squares(image, cal):
    m = interior(cal, neutral(image), margin=-40, exclude=[LEGEND_6] + TEXT_6)
    return m, find_markers(m, "square", range(40, 72, 3), 6, 0.55)


def fig6_fe(image):
    """Fig. 6: the hollow black squares, 'FE (sinusoidal)'. Black ink inside the frame (and a
    band around it: the first square sits on the left frame), legend and region labels left out."""
    cal = load(image, "6")
    m = interior(cal, neutral(image), margin=-40, exclude=[LEGEND_6] + TEXT_6)
    # the squares at 3.5, 5 and 7.5 are partly hidden under the blue dashed curve: threshold 0.55
    return read_markers(image, cal, m, "square", sizes=range(40, 72, 3), t=6, thr=0.55,
                        note="black FE square")


def fig6_line(image, at, kind):
    """Fig. 6: the solid black curve ('Analytical (sinusoidal)') or the blue dashed one
    ('Analytical (Biot)'). For the black curve the FE squares are found first and their outlines
    erased, so only the curve is left; legend and region labels are left out."""
    cal = load(image, "6")
    if kind == "biot":
        m = interior(cal, colour(image, "blue"), exclude=[LEGEND_6])
        return read_line(image, cal, at, m, window=60, note="blue dashed curve")
    m = interior(cal, neutral(image), exclude=[LEGEND_6] + TEXT_6)
    _, (pts, s) = _fig6_squares(image, cal)
    h = int(s / 2 + 8)
    for c, r, _ in pts:
        sub = m[max(0, int(r) - h):int(r) + h, max(0, int(c) - h):int(c) + h]
        # keep the curve's own pixels inside the square: erase only the outline band
        inner = int(s / 2 - 8)
        keep = m[max(0, int(r) - inner):int(r) + inner, max(0, int(c) - inner):int(c) + inner].copy()
        sub[:] = False
        m[max(0, int(r) - inner):int(r) + inner, max(0, int(c) - inner):int(c) + inner] = keep
    return read_line(image, cal, at, m, window=60, note="solid black curve, FE squares erased")


def fig4_curve(image, at, panel):
    """Fig. 4: the solid blue curve ('Analytical', Eq. 16), the only blue ink in each panel; in
    column 3 it includes the line at 0 beyond the Biot threshold."""
    cal = load(image, panel)
    m = interior(cal, colour(image, "blue"))
    return read_line(image, cal, at, m, note=f"blue curve, panel {panel}")


def fig4_fe(image, panel):
    """Fig. 4: the hollow black squares (FE). Dark neutral ink inside the frame lines (the grid
    is light grey, the curves coloured); a square on a frame line keeps three of its sides."""
    cal = load(image, panel)
    # the raster's square outlines are about 8 px wide at 1200 dpi: a dark core (~45 of 255) and
    # a grey edge (~118), both kept by the 150 threshold
    # the frame lines are kept: a square on a frame line shares a side with it (a frame line
    # alone fills a quarter of a square's outline, a frame corner half: below the threshold)
    m = interior(cal, neutral(image, thr=150.0), margin=-36)
    # the outlines sit on a 4 px raster grid and the blue curve hides parts of them: the ink is
    # widened by 3 px so the template finds them where they are slightly off its outline
    m = ndimage.binary_dilation(m, iterations=3)
    # overlapping squares make phantom outlines from their sides, weaker matches than the real
    # ones: a weak match within 0.6 of a size of a better one is dropped
    return read_markers(image, cal, m, "square", sizes=range(36, 62, 2), t=8, thr=0.66, nms=0.6,
                        off_frame=True,
                        note=f"black FE square, panel {panel}")


def fig4_biot(image, panel):
    """Fig. 4: the red downward triangle ('Biot mode (boundary)'), crossed by the blue curve."""
    cal = load(image, panel)
    # sizes from 56 px: a red cross drawn inside the triangle (rows b, c) otherwise matches
    # smaller triangles
    m = interior(cal, colour(image, "red"), margin=None)
    return read_markers(image, cal, m, "tri_down", sizes=range(56, 80, 2), t=6, thr=0.55,
                        note=f"red Biot-boundary triangle, panel {panel}")


def fig4_cross(image, panel):
    """Fig. 4: the red cross ('Post-buckling stability transition'): the red ink left after the
    Biot triangle's outline (and its surroundings) is removed, read at the centre of its box."""
    cal = load(image, panel)
    X, Y = cal["x"], cal["y"]
    m = interior(cal, colour(image, "red"), margin=None)
    pts, s = find_markers(m, "tri_down", range(36, 80, 3), 6, 0.55)
    for c, r, _ in pts:
        h = int(0.8 * s)
        m[max(0, int(r) - h):int(r) + h, max(0, int(c) - h):int(c) + h] = False
    lab, n = ndimage.label(m)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        area = int((lab[sl] == i).sum())
        if area < 150:
            continue
        r = (sl[0].start + sl[0].stop) / 2.0
        c = (sl[1].start + sl[1].stop) / 2.0
        hgt = sl[0].stop - sl[0].start
        err = 0.15 * hgt + 2 + max(Y.misfit, 0.5)
        lo, hi = Y.value(r + err), Y.value(r - err)
        out.append({"x": X.value(c), "y": Y.value(r), "lo": min(lo, hi), "hi": max(lo, hi),
                    "px": [c, r], "px_lo": r - err, "px_hi": r + err,
                    "note": f"red cross of {hgt} px, centre of its box; " + describe(cal)})
    return sorted(out, key=lambda d: d["x"])


def xs(lo, hi, step):
    n = int(round((hi - lo) / step))
    return [round(lo + i * step, 10) for i in range(n + 1)]
