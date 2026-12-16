"""Shared reading code for the figures of armstrong1965 (scanned plots with point markers).

Calibration. The scans are tilted by about half a degree. The frame's two axis lines are found
as the longest dark vertical run (the y axis) and the longest dark horizontal run (the x axis)
inside caller-given search bands; each line's centre is fitted as a straight line (column against
row for the y axis, row against column for the x axis), which gives its slope. A point (c, r) gets
skew-corrected coordinates u = c - sv * (r - r_ref) (constant along a line parallel to the y axis)
and v = r - sh * (c - c_ref) (constant along a line parallel to the x axis). Ticks are short dark
runs that start at an axis line and leave it on the caller-given side; their positions (in u or v)
are matched, in order, to the printed tick labels the caller reads off the figure, and fitted
value = a + b * position. The misfit is the largest residual at the ticks.

Markers. Each marker kind is a synthetic template (filled disk, filled triangle, ring, open
triangle, upright cross '+', diagonal cross 'x') of a size the caller measures on the image. The
score of a template at a pixel is the ink fraction under its 'on' pixels minus the ink fraction
under the 'off' pixels of its bounding square, so a line through a marker costs little and a
marker of another shape scores lower. Markers are the local maxima of the score above a threshold,
at least `sep` pixels apart, inside the plot box and outside caller-given exclusion boxes (the
legend). A marker's centre is the score-weighted centroid around the maximum.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve


def dark_mask(image, thr=None):
    g = image.astype(float).mean(axis=2)
    if thr is None:
        paper = float(np.percentile(g, 60))
        ink = float(np.percentile(g, 0.5))
        thr = (paper + ink) / 2
    return g < thr


def _runs(v):
    """(start, end exclusive) of runs of True."""
    v = np.concatenate([[False], v, [False]])
    d = np.diff(v.astype(int))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]))


def vline(dark, cols, rows=None):
    """The longest straight vertical line in the column band `cols` (rows limited to `rows`):
    returns (c0, sv, r_start, r_end, halfwidth), column = c0 + sv * row. The line is first placed
    at the band's column with most ink, then followed row by row (runs no wider than three times
    the typical width, within 6 px of the prediction), fitted, and followed again from the fit.
    Its extent is the longest stretch of followed rows with gaps under 12 rows."""
    r0, r1 = rows if rows else (0, dark.shape[0])
    prof = dark[r0:r1, cols[0]:cols[1]].sum(axis=0)
    c_guess = cols[0] + int(np.argmax(prof))
    pred = lambda r: c_guess  # noqa: E731
    for _ in range(3):
        rr, cc, ww = [], [], []
        for r in range(r0, r1):
            p = pred(r)
            lo = max(0, int(p) - 20)
            for a, b in _runs(dark[r, lo:int(p) + 21]):
                cen = (a + b - 1) / 2 + lo
                if abs(cen - p) <= 6 and b - a <= 16:
                    rr.append(r)
                    cc.append(cen)
                    ww.append(b - a)
                    break
        wmed = float(np.median(ww))
        keep = [i for i in range(len(rr)) if ww[i] <= 3 * wmed]
        rr = np.array(rr)[keep]
        cc = np.array(cc)[keep]
        # longest stretch
        best, start = (0, 0), 0
        for i in range(1, len(rr) + 1):
            if i == len(rr) or rr[i] - rr[i - 1] > 12:
                if rr[i - 1] - rr[start] > best[1] - best[0]:
                    best = (start, i - 1)
                start = i
        sel = slice(best[0], best[1] + 1)
        sv, c0 = np.polyfit(rr[sel], cc[sel], 1)
        pred = lambda r, sv=sv, c0=c0: c0 + sv * r  # noqa: E731
    return float(c0), float(sv), int(rr[best[0]]), int(rr[best[1]]), wmed / 2


def hline(dark, rows, cols=None):
    """The longest horizontal line with its centre in the row band `rows`: returns
    (r0, sh, c_start, c_end, halfwidth), row = r0 + sh * column."""
    c0, sv, s, e, hw = vline(dark.T, rows, cols)
    return c0, sv, s, e, hw


class Frame:
    """Skew-corrected coordinates and calibrated axes of one panel."""

    def __init__(self, dark, ycol_band, xrow_band, yside=+1, xside=-1, tick_len=(6, 45),
                 yrows=None, xcols=None):
        self.dark = dark
        self.yc0, self.sv, self.yr_s, self.yr_e, self.yhw = vline(dark, ycol_band, yrows)
        self.xr0, self.sh, self.xc_s, self.xc_e, self.xhw = hline(dark, xrow_band, xcols)
        self.yside, self.xside, self.tick_len = yside, xside, tick_len

    # skew-corrected coordinates: u along x, v along y
    def u(self, c, r):
        return c - self.sv * r

    def v(self, c, r):
        return r - self.sh * c

    def ycol(self, r):
        return self.yc0 + self.sv * r

    def xrow(self, c):
        return self.xr0 + self.sh * c

    def y_ticks(self):
        """v positions of ticks on the y axis."""
        lo, hi = self.tick_len
        cand = []
        for r in range(self.yr_s, self.yr_e):
            c = self.ycol(r)
            start = int(round(c + self.yside * (self.yhw + 2)))
            n = 0
            while 0 <= start + self.yside * n < self.dark.shape[1] and self.dark[r, start + self.yside * n]:
                n += 1
            cand.append(lo <= n + self.yhw + 2 <= hi)
        out = []
        for s, e in _runs(np.array(cand)):
            if e - s <= 14:
                r = self.yr_s + (s + e - 1) / 2
                out.append(self.v(self.ycol(r), r))
        return out

    def x_ticks(self):
        """u positions of ticks on the x axis."""
        lo, hi = self.tick_len
        cand = []
        for c in range(self.xc_s, self.xc_e):
            r = self.xrow(c)
            start = int(round(r + self.xside * (self.xhw + 2)))
            n = 0
            while 0 <= start + self.xside * n < self.dark.shape[0] and self.dark[start + self.xside * n, c]:
                n += 1
            cand.append(lo <= n + self.xhw + 2 <= hi)
        out = []
        for s, e in _runs(np.array(cand)):
            if e - s <= 14:
                c = self.xc_s + (s + e - 1) / 2
                out.append(self.u(c, self.xrow(c)))
        return out


def fit(positions, labels):
    """Fit value = a + b * position to ticks matched in order to labels; returns (a, b, misfit_px)."""
    p = np.array(positions, float)
    v = np.array(labels, float)
    if len(p) != len(v):
        raise ValueError(f"found {len(p)} ticks for {len(v)} labels: {list(np.round(p, 1))}")
    b, a = np.polyfit(p, v, 1)
    misfit = float(np.max(np.abs(p - (v - a) / b)))
    return float(a), float(b), max(misfit, 0.5)


def regular(positions, n):
    """The n positions that form the most evenly spaced run (drops stray tick-like marks)."""
    p = sorted(positions)
    best, bres = None, np.inf
    from itertools import combinations
    if len(p) > 16:
        raise ValueError("too many tick candidates")
    for comb in combinations(p, n):
        c = np.array(comb)
        k = np.arange(n)
        b, a = np.polyfit(k, c, 1)
        res = np.max(np.abs(c - (a + b * k)))
        if res < bres:
            best, bres = list(comb), res
    return best


# ---------------------------------------------------------------- markers

def template(kind, size, t=3):
    """(on, off) masks for a marker of this kind; size is the marker's width in pixels,
    t the outline thickness for open markers and crosses."""
    R = size / 2.0
    n = int(np.ceil(R)) + 3
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype(float)
    rr = np.hypot(xx, yy)
    box = (np.abs(xx) <= R + 2) & (np.abs(yy) <= R + 2)
    if kind in ("disk", "ring"):
        on = rr <= R if kind == "disk" else (rr <= R) & (rr >= R - t)
        off = box & (rr > R + 1.5) if kind == "disk" else box & ((rr > R + 1.5) | (rr < R - t - 1.5))
    elif kind in ("tri", "otri"):
        # apex up, centroid at origin, side = size
        h = size * np.sqrt(3) / 2
        top, bot = -2 * h / 3, h / 3

        def inside(d):
            return (yy <= bot - d) & (yy >= top + 2 * d) & \
                   (np.abs(xx) <= (yy - top) / np.sqrt(3) - d * 1.155)

        full = inside(0)
        if kind == "tri":
            on = full
        else:
            on = full & ~inside(t)
        grown = inside(-1.5)
        off = box & ~grown
        if kind == "otri":
            off = off | inside(t + 1.5)
    elif kind == "plus":
        on = ((np.abs(xx) <= t / 2) & (np.abs(yy) <= R)) | ((np.abs(yy) <= t / 2) & (np.abs(xx) <= R))
        off = box & ~(((np.abs(xx) <= t / 2 + 1.5) & (np.abs(yy) <= R + 1.5)) |
                      ((np.abs(yy) <= t / 2 + 1.5) & (np.abs(xx) <= R + 1.5)))
    elif kind == "cross":
        d1, d2 = np.abs(xx - yy) / np.sqrt(2), np.abs(xx + yy) / np.sqrt(2)
        lim = (np.abs(xx) <= R * 0.8) & (np.abs(yy) <= R)
        on = ((d1 <= t / 2) | (d2 <= t / 2)) & lim
        off = box & ~(((d1 <= t / 2 + 1.5) | (d2 <= t / 2 + 1.5)) & (np.abs(xx) <= R * 0.8 + 1.5) & (np.abs(yy) <= R + 1.5))
    else:
        raise ValueError(kind)
    return on.astype(float), off.astype(float)


def score(dark, kind, size, t=3):
    on, off = template(kind, size, t)
    d = dark.astype(float)
    s_on = fftconvolve(d, on[::-1, ::-1], mode="same") / on.sum()
    s_off = fftconvolve(d, off[::-1, ::-1], mode="same") / off.sum()
    return s_on - s_off


def peaks(sc, thr, sep, box, exclude=()):
    """Local maxima of the score above thr, at least sep apart, inside box (c0, r0, c1, r1),
    outside each exclusion box; returns [(col, row, score)] with sub-pixel centroids."""
    m = sc.copy()
    c0, r0, c1, r1 = box
    mask = np.zeros_like(m, bool)
    mask[int(r0):int(r1), int(c0):int(c1)] = True
    for e0, f0, e1, f1 in exclude:
        mask[int(f0):int(f1), int(e0):int(e1)] = False
    m[~mask] = -1
    mx = ndi.maximum_filter(m, size=int(sep))
    rr, cc = np.nonzero((m == mx) & (m > thr))
    out = []
    for r, c in zip(rr, cc):
        win = m[max(0, r - 2):r + 3, max(0, c - 2):c + 3]
        w = np.clip(win - (m[r, c] - 0.1), 0, None)
        if w.sum() > 0:
            yy, xx = np.mgrid[max(0, r - 2):r + 3, max(0, c - 2):c + 3]
            out.append((float((xx * w).sum() / w.sum()), float((yy * w).sum() / w.sum()), float(m[r, c])))
        else:
            out.append((float(c), float(r), float(m[r, c])))
    # suppress maxima on plateaus closer than sep
    out.sort(key=lambda p: -p[2])
    kept = []
    for p in out:
        if all(np.hypot(p[0] - q[0], p[1] - q[1]) >= sep for q in kept):
            kept.append(p)
    return sorted(kept)


def readings(frame, pts, ax, bx, ay, by, xmis, ymis, loc_px, note):
    """Turn marker centres into readings with 95% intervals: the marker's centring (loc_px) and
    each axis's calibration misfit, added in quadrature for y; x carries its own interval in the note."""
    res = []
    for c, r, s in pts:
        x = ax + bx * frame.u(c, r)
        y = ay + by * frame.v(c, r)
        e = abs(by) * float(np.hypot(loc_px, ymis))
        ex = abs(bx) * float(np.hypot(loc_px, xmis))
        res.append({"x": float(x), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                    "px": [float(c), float(r)],
                    "note": f"{note}; x +/- {ex:.2g}; score {s:.2f}"})
    return sorted(res, key=lambda d: d["x"])
