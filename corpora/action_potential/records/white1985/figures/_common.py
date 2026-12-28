"""Shared helpers for the figure readings of white1985 (clean black line drawings, read at 1200 dpi).

- Axes: the abscissa and the ordinate are fitted as straight lines through their own dark pixels, so a
  small tilt of the scan is taken out; tick marks are found next to the axis near a rough pixel position
  and matched to the printed labels; each axis is a least-squares line, whose largest tick residual (px)
  goes into every interval.
- Markers: a rough pixel position of each marker (seen on the crop) is refined to the best match of a
  disc (solid) or a ring (open) of the size measured on the markers themselves.
- Error bars: the vertical line through a marker is followed out of it, up and down, to its cap.
Pixel positions are the only things typed in besides the axis labels; no data value is.
"""
import importlib.util
import os

import numpy as np
from scipy.signal import fftconvolve


def dark_mask(image, thr=128):
    g = np.asarray(image, float)
    return (g[..., :3].mean(axis=2) if g.ndim == 3 else g) < thr


def runs(v, min_len=4, gap=2):
    """(start, end) of the runs of True, bridging gaps of up to `gap`, at least `min_len` long"""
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


def line_through(dark, along, r0, half, horizontal, max_thick=30):
    """Straight line through an axis: its centre at each position of `along` near r0 (only where the
    dark run is as thin as an axis). Returns (slope, intercept) and the median thickness."""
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
        k = np.abs(np.polyval(c, p) - q) < 5
    return c, float(np.median(th))


class Axes:
    """x_ticks and y_ticks: [(rough pixel, label)]; base_row, axis_col: rough pixels of the axis lines."""

    def __init__(self, dark, base_row, axis_col, x_span, y_span, x_ticks, y_ticks, y_zero=None, x_zero=None, reach=(12, 24)):
        self.h, self.th = line_through(dark, range(x_span[0], x_span[1], 7), base_row, 30, True)
        self.v, self.tv = line_through(dark, range(y_span[0], y_span[1], 7), axis_col, 30, False)
        xs, ys = [], []
        for c0, lab in x_ticks:
            r = np.polyval(self.h, c0)
            v = dark[int(r - self.th / 2 - reach[1]):int(r - self.th / 2 - reach[0]), :].mean(axis=0) > 0.5
            s, e = nearest_run(v, c0, 40)
            xs.append((self._u((s + e) / 2, r), lab))
        for r0, lab in y_ticks:
            c = np.polyval(self.v, r0)
            v = dark[:, int(c + self.tv / 2 + reach[0]):int(c + self.tv / 2 + reach[1])].mean(axis=1) > 0.5
            s, e = nearest_run(v, r0, 40)
            ys.append((self._w(c, (s + e) / 2), lab))
        if y_zero is not None:      # the abscissa itself stands at this value
            ys.append((0.0, y_zero))
        if x_zero is not None:      # the ordinate itself stands at this value
            xs.append((0.0, x_zero))
        self.xs, self.ys = xs, ys
        self.ax, self.mx = self._fit(xs)
        self.ay, self.my = self._fit(ys)

    @staticmethod
    def _fit(t):
        p, v = np.array(t, float).T
        c = np.polyfit(p, v, 1)
        return c, float(np.max(np.abs((np.polyval(c, p) - v) / c[0])))

    def _u(self, c, r):             # distance from the ordinate, along the row
        return c - np.polyval(self.v, r)

    def _w(self, c, r):             # distance from the abscissa, along the column (up is negative)
        return r - np.polyval(self.h, c)

    def x(self, c, r):
        return float(np.polyval(self.ax, self._u(c, r)))

    def y(self, c, r):
        return float(np.polyval(self.ay, self._w(c, r)))


def _score(dark, c, r, kind, R, stroke, win):
    """best centre within `win` of (c, r) for a marker of outer radius R, and its score"""
    m = int(R + 8)
    y, x = np.mgrid[-m:m + 1, -m:m + 1]
    d = np.hypot(x, y)
    if kind == "solid":
        ink, blank = d <= R - 1, (d >= R + 2) & (d <= R + 7)
    else:
        ink, blank = (d <= R - 1) & (d >= R - stroke + 1), d <= R - stroke - 2
    k = ink / ink.sum() - (0.5 if kind == "solid" else 1.0) * blank / blank.sum()
    c, r = int(round(c)), int(round(r))
    M = m + win
    P = np.pad(dark.astype(float), M)[r:r + 2 * M + 1, c:c + 2 * M + 1]
    s = fftconvolve(P, k[::-1, ::-1], mode="valid")
    j = np.argwhere(s >= s.max() - 0.01).mean(axis=0)
    return c + j[1] - win, r + j[0] - win, float(s.max())


def markers(dark, seeds, kind, R0, stroke=9, win=22):
    """Refine every seed; the radius is the one that fits the markers best together."""
    best = max(range(int(R0) - 5, int(R0) + 6),
               key=lambda R: np.median([_score(dark, c, r, kind, R, stroke, win)[2] for c, r in seeds]))
    return best, [_score(dark, c, r, kind, best, stroke, win) for c, r in seeds]


def points(ax, ms, what, extra=None):
    out = []
    for i, (c, r, s) in enumerate(ms):
        e = 4.0 + ax.my + (extra or {}).get(i, 0.0)
        out.append({"x": ax.x(c, r), "y": ax.y(c, r), "lo": ax.y(c, r + e), "hi": ax.y(c, r - e),
                    "px": [float(c), float(r)], "px_lo": float(r + e), "px_hi": float(r - e),
                    "note": "%s; match %.2f; interval: %.0f px centring + %.1f px y-axis misfit; x-axis misfit %.1f px" % (
                        what, s, e - ax.my, ax.my, ax.mx)})
    return sorted(out, key=lambda p: p["x"])


def bar_end(dark, c, r, R, sign, reach=130):
    """Row of the error-bar cap beyond the marker, upward (sign -1) or downward (+1): the line through
    the marker is followed until it ends; its last widening is the cap. None if it does not leave it."""
    edge = r + sign * (R + 2)
    last, miss = None, 0
    for k in range(reach):
        q = int(round(edge + sign * k))
        if not 0 <= q < dark.shape[0]:
            break
        if dark[q, int(c) - 7:int(c) + 8].any():
            last, miss = q, 0
        else:
            miss += 1
            if miss > 8:
                break
    if last is None:
        return None
    near = [q for q in range(min(last, last - sign * 16), max(last, last - sign * 16) + 1)
            if dark[q, int(c) - 26:int(c) + 27].sum() >= 24]
    return float(np.mean(near)) if near else None


def with_bars(dark, ax, ms, R, what):
    out = []
    for c, r, s in ms:
        p = points(ax, [(c, r, s)], what)[0]
        up, dn = bar_end(dark, c, r, R, -1), bar_end(dark, c, r, R, +1)
        e = 5.0 + ax.my
        # every bar that can be seen shows both caps; ink on one side only is the curve, the abscissa or
        # a neighbouring marker
        if up is None or dn is None or up > r - R - 6 or dn < r + R + 6:
            up, dn, why = r - R, r + R, "no error bar leaves the marker: at most the marker"
        else:
            why = "both ends of the error bar read at their caps"
        p.update(bar_hi=ax.y(c, up), bar_lo=ax.y(c, dn), bar_hi_outer=ax.y(c, up - e), bar_lo_outer=ax.y(c, dn + e))
        p["note"] += "; " + why
        out.append(p)
    return sorted(out, key=lambda p: p["x"])


def load(name):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    s = importlib.util.spec_from_file_location(name[:-3], p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m
