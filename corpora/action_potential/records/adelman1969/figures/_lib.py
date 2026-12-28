"""Shared helpers for the figure readings of adelman1969 (black line drawings of a bilevel scan, read at 1200 dpi;
one dot of the scan is about 7 px here).

- Axes: ordinate and abscissa are each fitted as a straight line through their own dark pixels, so a tilt of the
  scan is taken out; every tick mark is found beside its axis near a rough pixel position and matched to the
  printed label; each scale is a least-squares line, and its largest tick residual (px) goes into every interval.
- Markers: a rough pixel position of each marker, seen on the crop, is refined to the best match of its shape
  (disc, ring or half-filled circle, square, triangle) at a size measured on the markers themselves.
- Curves: at each position the dark run nearest to a rough guide line is taken in some 25 neighbouring columns; a
  straight line through the middles of those runs gives the value.
Rough pixel positions and axis labels are the only things typed in; no data value is.
"""
import numpy as np
from scipy.signal import fftconvolve


def dark_mask(image, thr=128):
    g = np.asarray(image)       # a black and white scan: one channel holds everything
    return (g[..., 1] if g.ndim == 3 else g) < thr


def runs(v, min_len=4, gap=2):
    out = []
    for i in np.flatnonzero(v):
        if out and i - out[-1][1] <= gap + 1:
            out[-1][1] = int(i)
        else:
            out.append([int(i), int(i)])
    return [(a, b) for a, b in out if b - a + 1 >= min_len]


def nearest_run(v, x0, win):
    lo = max(0, int(x0 - win))
    rs = [(a + lo, b + lo) for a, b in runs(v[lo:int(x0 + win) + 1])]
    if not rs:
        raise ValueError("no dark run within %d px of %d" % (win, x0))
    return min(rs, key=lambda r: abs((r[0] + r[1]) / 2 - x0))


def line_through(dark, along, r0, half, horizontal, max_thick=26):
    p, q, th = [], [], []
    for a in along:
        v = dark[:, a] if horizontal else dark[a, :]
        try:
            s, e = nearest_run(v, r0, half)
        except ValueError:
            continue
        if e - s + 1 <= max_thick:
            p.append(a)
            q.append((s + e) / 2)
            th.append(e - s + 1)
    p, q = np.array(p), np.array(q)
    k = np.ones(len(p), bool)
    for _ in range(3):
        c = np.polyfit(p[k], q[k], 1)
        k = np.abs(np.polyval(c, p) - q) < 8
    return c, float(np.median(th))


class Axes:
    """x_ticks, y_ticks: [(rough pixel, label)]. x_side, y_side: where the tick marks leave the axis (-1 above or
    left, +1 below or right). y_zero: the value at which the abscissa itself stands, if it does; x_zero likewise.
    x_log, y_log: the labels are on a logarithmic scale."""

    def __init__(self, dark, base_row, axis_col, x_span, y_span, x_ticks, y_ticks, y_zero=None, x_zero=None,
                 reach=(18, 40), x_side=-1, y_side=1, x_log=False, y_log=False, half=32):
        self.x_log, self.y_log = x_log, y_log
        self.h, self.th = line_through(dark, range(x_span[0], x_span[1], 7), base_row, half, True)
        self.v, self.tv = line_through(dark, range(y_span[0], y_span[1], 7), axis_col, half, False)
        xs, ys = [], []
        for c0, lab in x_ticks:
            r = np.polyval(self.h, c0)
            a, b = sorted((r + x_side * reach[0], r + x_side * reach[1]))
            s, e = nearest_run(dark[int(a):int(b), :].mean(axis=0) > 0.5, c0, 34)
            xs.append((self._u((s + e) / 2, r), np.log10(lab) if x_log else lab))
        for r0, lab in y_ticks:
            c = np.polyval(self.v, r0)
            a, b = sorted((c + y_side * reach[0], c + y_side * reach[1]))
            s, e = nearest_run(dark[:, int(a):int(b)].mean(axis=1) > 0.5, r0, 34)
            ys.append((self._w(c, (s + e) / 2), np.log10(lab) if y_log else lab))
        if y_zero is not None:
            ys.append((0.0, y_zero))
        if x_zero is not None:
            xs.append((0.0, x_zero))
        self.xs, self.ys = xs, ys
        self.ax, self.mx = self._fit(xs)
        self.ay, self.my = self._fit(ys)

    @staticmethod
    def _fit(t):
        p, v = np.array(t, float).T
        c = np.polyfit(p, v, 1)
        return c, float(np.max(np.abs((np.polyval(c, p) - v) / c[0])))

    def _u(self, c, r):
        return c - np.polyval(self.v, r)

    def _w(self, c, r):
        return r - np.polyval(self.h, c)

    def x(self, c, r):
        v = float(np.polyval(self.ax, self._u(c, r)))
        return 10 ** v if self.x_log else v

    def y(self, c, r):
        v = float(np.polyval(self.ay, self._w(c, r)))
        return 10 ** v if self.y_log else v

    def col(self, x, r):
        """column at which the abscissa reads x, on row r"""
        v = np.log10(x) if self.x_log else x
        return float((v - self.ax[1]) / self.ax[0] + np.polyval(self.v, r))


# ---- markers

def _kernel(kind, R, stroke):
    m = int(R + 8)
    y, x = np.mgrid[-m:m + 1, -m:m + 1]
    if kind in ("solid", "ring", "half"):
        d = np.hypot(x, y)
    elif kind in ("square", "blob"):
        d = np.maximum(np.abs(x), np.abs(y))
    else:                       # triangle, apex up, centred on its bounding box, 2R high and 2W wide
        W = R * (1.2 if kind.endswith("wide") else 1.05)
        side = ((y + R) * W / (2.0 * R) - np.abs(x)) * 2 * R / np.hypot(2 * R, W)
        d = R - np.minimum(R - y, side)
        kind = "tri_solid" if kind.startswith("tri_solid") else "tri"
    out = (d >= R + 3) & (d <= R + 7)
    if kind in ("solid", "blob", "tri_solid"):
        return (d <= R - 2) / np.sum(d <= R - 2) - 0.6 * out / out.sum()
    ink = (d <= R - 2) & (d >= R - stroke + 2)
    k = ink / ink.sum() - 0.6 * out / out.sum()
    if kind != "half":          # a half-filled circle is matched on its outline alone
        hole = d <= R - stroke - 3
        if hole.any():
            k = k - 0.6 * hole / hole.sum()
    return k


def _best(dark, c, r, kind, R, stroke, win):
    k = _kernel(kind, R, stroke)
    c, r = int(round(c)), int(round(r))
    M = k.shape[0] // 2 + win
    P = np.zeros((2 * M + 1, 2 * M + 1))        # the window around the seed; blank beyond the edge of the crop
    r0, c0, r1, c1 = max(r - M, 0), max(c - M, 0), min(r + M + 1, dark.shape[0]), min(c + M + 1, dark.shape[1])
    P[r0 - r + M:r1 - r + M, c0 - c + M:c1 - c + M] = dark[r0:r1, c0:c1]
    s = fftconvolve(P, k[::-1, ::-1], mode="valid")
    j = np.argwhere(s >= s.max() - 0.01).mean(axis=0)
    return c + j[1] - win, r + j[0] - win, float(s.max())


def markers(dark, seeds, kind, R0, stroke=12, win=16):
    best = max(range(int(R0) - 4, int(R0) + 5),
               key=lambda R: np.median([_best(dark, q[0], q[1], kind, R, stroke, win)[2] for q in seeds]))
    return best, [_best(dark, q[0], q[1], kind, best, stroke, win) + ((q[2] if len(q) > 2 else 0.0),) for q in seeds]


def points(ax, ms, what, snap=None, tri=0):
    """tri: half the height of the triangles, if the markers are triangles. snap: (values, tolerance): a marker whose abscissa is within the tolerance of a value stands at that value."""
    out = []
    for c, r, s, more in ms:
        # a triangle stands at its centroid, a third of its half height below the middle of its bounding box: taken so, the
        # triangles of Fig. 5 fall on hundredths like its circles and squares, and those of Fig. 7 agree with Figs. 8 and 9
        r = r + tri / 3.0
        e = 6.0 + ax.my + more + (4.0 if tri else 0.0)
        x = ax.x(c, r)
        note = "%s; match %.2f; interval %.0f px" % (what, s, e)
        if snap is not None:
            near = min(snap[0], key=lambda v: abs(np.log10(v / x)) if ax.x_log else abs(v - x))
            off = abs(near / x - 1) if ax.x_log else abs(near - x)
            if off <= snap[1]:
                note += "; drawn at x = %.4g, taken as %g" % (x, near)
                x = float(near)
        out.append({"x": x, "y": ax.y(c, r), "lo": min(ax.y(c, r + e), ax.y(c, r - e)),
                    "hi": max(ax.y(c, r + e), ax.y(c, r - e)), "px": [float(c), float(r)],
                    "px_lo": float(r + e), "px_hi": float(r - e), "note": note})
    return sorted(out, key=lambda p: p["x"])


# ---- curves

def curve(dark, ax, at, guide, what, win=45, half=12, max_len=None, more=0.0, min_cols=9):
    """guide: rough (column, row) points on the curve; the run nearest to it is followed."""
    gx, gy = np.array(guide, float).T
    out = []
    for x in at:
        c = ax.col(x, float(np.interp(gx.mean(), gx, gy)))
        for _ in range(3):
            c = ax.col(x, float(np.interp(c, gx, gy)))
        cols, mid, ln = [], [], []
        for k in range(int(round(c)) - half, int(round(c)) + half + 1):
            g = float(np.interp(k, gx, gy))
            try:
                s, e = nearest_run(dark[:, k], g, win + 60)
            except ValueError:
                continue
            if abs((s + e) / 2 - g) <= win and (max_len is None or e - s + 1 <= max_len):
                cols.append(k - c)
                mid.append((s + e) / 2)
                ln.append(e - s + 1)
        if len(cols) < min_cols:
            out.append({"x": float(x), "y": None, "note": "%s: the curve is not clear at this position" % what})
            continue
        slope, r = np.polyfit(cols, mid, 1)
        e = 4.0 + ax.my + abs(slope) * (3.0 + ax.mx) + more
        ys = ax.y(c, r + e), ax.y(c, r - e)
        out.append({"x": float(x), "y": ax.y(c, r), "lo": min(ys), "hi": max(ys), "px": [float(c), float(r)],
                    "px_lo": float(r + e), "px_hi": float(r - e),
                    "note": "%s; slope %.2f px/px, line %d px high; interval %.0f px" % (what, slope, np.median(ln), e)})
    return out


def straight(dark, p0, p1, gaps=(), win=22, max_len=40, step=5):
    """Least-squares straight line along a drawn straight line from about p0 to about p1, without the columns of `gaps`
    (markers, other lines). Returns (slope, intercept) in px and the rms scatter."""
    q, m = [], []
    for k in range(int(p0[0]) + 10, int(p1[0]) - 9, step):
        if any(a <= k <= b for a, b in gaps):
            continue
        g = p0[1] + (p1[1] - p0[1]) * (k - p0[0]) / (p1[0] - p0[0])
        try:
            s, e = nearest_run(dark[:, k], g, win + 20)
        except ValueError:
            continue
        if abs((s + e) / 2 - g) <= win and e - s + 1 <= max_len:
            q.append(k)
            m.append((s + e) / 2)
    q, m = np.array(q, float), np.array(m)
    k = np.ones(len(q), bool)
    for _ in range(3):
        c = np.polyfit(q[k], m[k], 1)
        k = np.abs(np.polyval(c, q) - m) < 6
    return c, float(np.sqrt(np.mean((np.polyval(c, q[k]) - m[k]) ** 2)))
