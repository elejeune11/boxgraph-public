"""Shared reading code for the boxed plots of this paper (all panels have a full frame with
tick marks pointing inwards, mirrored on opposite sides).

Calibration: the frame is found as the long dark neutral lines. A tick is a short dark run
that leaves the frame inwards at the same position on two opposite sides (so a curve that
touches one side does not make a tick); the ticks found are matched in order to the printed
labels the caller passes (major ticks only when `major` is set: minor ticks are shorter), and
a straight line (in log10 for a log axis) is fitted through them; the largest misfit in pixels
is carried into every interval.

Readings:
- curve(): in a narrow band of columns at each x, the pixels of the curve's colour are split
  into vertical runs; the longest run is the curve (thin annotation lines such as slope
  triangles are shorter); the value is the middle of that run and the 95% interval is the run
  widened by the misfit and one pixel.
- markers(): connected blobs of a colour, of a size of a marker; the value is the blob centre,
  the interval is the centre +- (misfit + 1 px + a quarter of the blob height: the centre of a
  partly hidden marker is uncertain by that much). Blobs inside `exclude` boxes (given as
  fractions of the plot box, for the legend) are left out.
"""
import math

import numpy as np
from scipy import ndimage


def _group(idx):
    groups, cur = [], []
    for i in sorted(idx) + [None]:
        if cur and (i is None or i != cur[-1] + 1):
            groups.append(cur)
            cur = []
        if i is not None:
            cur.append(i)
    return groups


def _longest(v, gap=2):
    best, start, last = 0, None, None
    for i, x in enumerate(list(v) + [False] * (gap + 2)):
        if x:
            if start is None:
                start = i
            last = i
        elif start is not None and i - last > gap:
            best = max(best, last + 1 - start)
            start = None
    return best


def neutral_dark(image, level=110):
    im = image.astype(int)
    hi, lo = im.max(axis=2), im.min(axis=2)
    return (hi < level) & (hi - lo < 50)


def frame(image):
    d = neutral_dark(image)
    H, W = d.shape
    rows = _group([r for r in range(H) if _longest(d[r]) >= 0.55 * W])
    cols = _group([c for c in range(W) if _longest(d[:, c]) >= 0.45 * H])
    if len(rows) < 2 or len(cols) < 2:
        raise ValueError("frame not found")
    return d, (cols[0][-1] + 1, rows[0][-1] + 1, cols[-1][0], rows[-1][0])  # interior c0, r0, c1, r1


def _edge_ticks(strip, lo, hi, thick):
    """Positions (along the strip's columns) where a dark run of length lo..hi starts at row 0-2."""
    n = strip.shape[0]
    lens = []
    for j in range(strip.shape[1]):
        k = 0
        while k < 3 and k < n and not strip[k, j]:
            k += 1
        m = 0
        while k + m < n and strip[k + m, j]:
            m += 1
        lens.append(m if k <= 2 else 0)
    good = [j for j, m in enumerate(lens) if lo <= m <= hi]
    return [((g[0] + g[-1]) / 2 + 0.5, max(lens[q] for q in g)) for g in _group(good) if len(g) <= thick]


def _both(a, b, tol):
    out = []
    for x, la in a:
        near = [(y, lb) for y, lb in b if abs(y - x) <= tol]
        if near:
            y, lb = min(near, key=lambda t: abs(t[0] - x))
            out.append(((x + y) / 2, min(la, lb)))
    return out


def ticks(d, b):
    c0, r0, c1, r1 = b
    w, h = c1 - c0, r1 - r0
    thick = max(4, (w + h) // 150)
    lo_x, hi_x = max(3, h // 120), max(6, h // 12)
    lo_y, hi_y = max(3, w // 120), max(6, w // 12)
    bottom = _edge_ticks(d[r1 - 1:r0:-1, c0:c1], lo_x, hi_x, thick)
    top = _edge_ticks(d[r0:r1, c0:c1], lo_x, hi_x, thick)
    left = _edge_ticks(d[r0:r1, c0:c1].T, lo_y, hi_y, thick)
    right = _edge_ticks(d[r0:r1, c1 - 1:c0:-1].T, lo_y, hi_y, thick)
    tol = max(3.0, w / 250)
    xt = [(c0 + x, n) for x, n in _both(bottom, top, tol)]
    yt = [(r0 + y, n) for y, n in _both(left, right, tol)]
    return xt, yt


def _major(tk):
    if not tk:
        return []
    longest = max(n for _, n in tk)
    return [p for p, n in tk if n >= 0.7 * longest]


def _fit(pix, labels, log):
    if len(pix) != len(labels):
        raise ValueError(f"found {len(pix)} ticks for {len(labels)} labels: {[round(p, 1) for p in pix]}")
    v = np.array([math.log10(x) if log else x for x in labels], float)
    p = np.array(pix, float)
    bb, a = np.polyfit(p, v, 1)
    misfit = float(np.max(np.abs(p - (v - a) / bb))) if len(p) > 2 else 0.0
    return a, bb, misfit


class Cal:
    def __init__(self, image, x_labels, y_labels, x_log=False, y_log=False, major_x=True, major_y=True,
                 x_drop=(), y_drop=()):
        """x_drop/y_drop: indices (in order) of found ticks to leave out before matching, for a
        tick hidden or doubled by a curve (the caller says which and why)."""
        self.d, self.box = frame(image)
        xt, yt = ticks(self.d, self.box)
        xs = sorted(_major(xt) if major_x else [p for p, _ in xt])
        ys = sorted(_major(yt) if major_y else [p for p, _ in yt])
        xs = [p for i, p in enumerate(xs) if i not in x_drop]
        ys = [p for i, p in enumerate(ys) if i not in y_drop]
        self.xs, self.ys = xs, ys
        self.x_log, self.y_log = x_log, y_log
        self.ax, self.bx, self.mx = _fit(xs, sorted(x_labels), x_log)
        self.ay, self.by, self.my = _fit(ys, sorted(y_labels, reverse=True), y_log)

    def xv(self, col):
        u = self.ax + self.bx * col
        return 10 ** u if self.x_log else u

    def yv(self, row):
        u = self.ay + self.by * row
        return 10 ** u if self.y_log else u

    def col(self, x):
        u = math.log10(x) if self.x_log else x
        return (u - self.ax) / self.bx

    def note(self):
        return f"calibration misfit x {self.mx:.2f} px, y {self.my:.2f} px"


def color(image, kind):
    im = image.astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    if kind == "black":
        return neutral_dark(image, 110)
    if kind == "red":
        return (r > 150) & (g < 110) & (b < 110)
    if kind == "green":  # dark green markers
        return (g > 70) & (r < 70) & (b < 70) & (g - r > 40)
    if kind == "purple":
        return (b > 130) & (r > 60) & (r < 170) & (g < 60)
    if kind == "fill_red":  # dark red circle fill
        return (r > 140) & (g < 60) & (b < 60)
    if kind == "fill_blue":  # medium blue circle fill
        return (b > 150) & (r < 60) & (g > 50) & (g < 140)
    if kind == "fill_orange":
        return (r > 200) & (g > 100) & (g < 190) & (b < 90)
    if kind == "fill_lightblue":
        return (r > 140) & (r < 215) & (g > 185) & (g < 235) & (b > 225)
    if kind == "blue":  # a saturated dark blue line
        return (b > 140) & (r < 90) & (g < 90)
    if kind == "blue_marker":  # the light royal blue of the "Num" dots
        return (b > 170) & (r < 150) & (g < 160) & (b - r > 60)
    raise ValueError(kind)


def inside(cal, mask, inset=6):
    c0, r0, c1, r1 = cal.box
    m = np.zeros_like(mask)
    m[r0 + inset:r1 - inset, c0 + inset:c1 - inset] = mask[r0 + inset:r1 - inset, c0 + inset:c1 - inset]
    return m


def blank(cal, mask, exclude):
    """Clear the boxes `exclude` (fractions of the plot box: fx0, fy0, fx1, fy1), e.g. a legend."""
    c0, r0, c1, r1 = cal.box
    m = mask.copy()
    for a, e, b, f in exclude:
        m[int(r0 + e * (r1 - r0)):int(r0 + f * (r1 - r0)) + 1, int(c0 + a * (c1 - c0)):int(c0 + b * (c1 - c0)) + 1] = False
    return m


def curve(image, cal, at, mask, note="", min_run=0, exclude=()):
    mask = blank(cal, inside(cal, mask), exclude)
    half = max(1, int(round((cal.box[2] - cal.box[0]) / 500)))
    pad = cal.my + 1.0
    out = []
    for x in at:
        col = cal.col(x)
        cs = int(round(col))
        band = mask[:, max(0, cs - half):cs + half + 1].any(axis=1)
        runs = [(g[0], g[-1] + 1) for g in _group(list(np.nonzero(band)[0]))]
        runs = [r for r in runs if r[1] - r[0] >= min_run]
        if not runs:
            out.append({"x": x, "y": None, "note": "no curve pixels in this column"})
            continue
        top, bot = max(runs, key=lambda r: r[1] - r[0])
        mid = (top + bot) / 2
        ya, yb = cal.yv(top - pad), cal.yv(bot + pad)
        out.append({"x": x, "y": float(cal.yv(mid)), "lo": float(min(ya, yb)), "hi": float(max(ya, yb)),
                    "px": [float(col), float(mid)], "px_lo": float(top), "px_hi": float(bot),
                    "note": f"{note}{cal.note()}"})
    return out


def markers(image, cal, mask, exclude=(), min_area=200, max_area=None, note="", opening=0, min_side=0):
    mask = inside(cal, mask)
    if opening:
        mask = ndimage.binary_opening(mask, structure=np.ones((opening, opening), bool))
    c0, r0, c1, r1 = cal.box
    lab, n = ndimage.label(mask)
    blobs = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        if len(rr) < min_area or (max_area and len(rr) > max_area):
            continue
        if min(rr.max() - rr.min() + 1, cc.max() - cc.min() + 1) < min_side:
            continue  # a dash of a dashed line or a text stroke, not a marker
        r, c = rr.mean() + 0.5, cc.mean() + 0.5
        fx, fy = (c - c0) / (c1 - c0), (r - r0) / (r1 - r0)
        if any(a <= fx <= b and e <= fy <= f for a, e, b, f in exclude):
            continue
        blobs.append((rr, cc, r, c))
    if not blobs:
        return []
    # a whole marker is the largest blob; a much smaller one is partly hidden under another
    # marker, and its centre may be anywhere within a whole marker's half height of the visible part
    full_area = max(len(b[0]) for b in blobs)
    full_h = max(b[0].max() - b[0].min() + 1 for b in blobs)
    out = []
    for rr, cc, r, c in blobs:
        hgt = rr.max() - rr.min() + 1
        hidden = len(rr) < 0.8 * full_area
        pad = cal.my + 1.0 + (0.5 * full_h if hidden else 0.25 * hgt)
        why = "partly hidden marker; " if hidden else ""
        ya, yb = cal.yv(r - pad), cal.yv(r + pad)
        out.append({"x": float(cal.xv(c)), "y": float(cal.yv(r)), "lo": float(min(ya, yb)),
                    "hi": float(max(ya, yb)), "px": [float(c), float(r)],
                    "px_lo": float(r - pad), "px_hi": float(r + pad),
                    "note": f"{note}{why}marker of {len(rr)} px; {cal.note()}"})
    return sorted(out, key=lambda t: t["x"])


def load(name):
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("wang2023_" + name, Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
