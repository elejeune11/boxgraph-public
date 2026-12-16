"""Shared reading code for the point plots of armstrong1965 (scanned, tilted by about half a degree).

Axes. The panel's y axis is the longest dark vertical line in a caller-given column band and its
x axis the longest dark horizontal line in a caller-given row band (found and fitted by _ab.vline
and _ab.hline, which give each line's slope). Points get skew-corrected coordinates
u = c - sv * r (constant along a line parallel to the y axis) and v = r - sh * c (constant along a
line parallel to the x axis).

Ticks. Along each axis line, a tick is a stretch of at most 14 px where ink leaves the line on
the caller-given side for at least `min_len` px (and less than `max_len`, so that a frame line or
a zero line crossing the axis can be told by its length when the caller asks). The tick
positions are matched, in order, to the printed tick labels the caller gives (read off the
figure), and value = a + b * position is fitted by least squares. The misfit is the largest
residual at the ticks, in pixels.

Markers. Every marker kind in the panel is scored with the synthetic templates of _ab (filled
disk, filled triangle, ring, open triangle, upright cross '+', diagonal cross 'x', and here also
filled and open squares) at the size the caller measured on the image. A marker of the wanted
kind is a local maximum of its score above a threshold, inside the plot box and outside
exclusion boxes (legend, labels), whose score is not beaten by more than `margin` by any other
kind present in the panel within a few pixels: this keeps a filled triangle from being read as a
disk and the reverse. Its centre is the score-weighted centroid around the maximum.

Intervals. A marker's 95% interval in y is its centring uncertainty (a quarter of the marker size
for clear markers, half for markers that overlap another) added in quadrature to the y
calibration misfit, converted to data units. The x interval is given in the note.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage as ndi

_s = importlib.util.spec_from_file_location("_ab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_ab.py"))
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)


def _runlen(d, r, c, dr, dc):
    n = 0
    while 0 <= r < d.shape[0] and 0 <= c < d.shape[1] and d[r, c]:
        n += 1
        r += dr
        c += dc
    return n


def square_template(size, filled, t=3):
    R = size / 2.0
    n = int(np.ceil(R)) + 3
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype(float)
    box = (np.abs(xx) <= R + 2) & (np.abs(yy) <= R + 2)
    sq = (np.abs(xx) <= R) & (np.abs(yy) <= R)
    if filled:
        on = sq
        off = box & ~((np.abs(xx) <= R + 1.5) & (np.abs(yy) <= R + 1.5))
    else:
        inner = (np.abs(xx) <= R - t) & (np.abs(yy) <= R - t)
        on = sq & ~inner
        off = (box & ~((np.abs(xx) <= R + 1.5) & (np.abs(yy) <= R + 1.5))) | \
              ((np.abs(xx) <= R - t - 1.5) & (np.abs(yy) <= R - t - 1.5))
    return on.astype(float), off.astype(float)


def score(dark, kind, size, t):
    if kind in ("sq", "osq"):
        from scipy.signal import fftconvolve
        on, off = square_template(size, kind == "sq", t)
        d = dark.astype(float)
        return fftconvolve(d, on[::-1, ::-1], mode="same") / on.sum() - \
            fftconvolve(d, off[::-1, ::-1], mode="same") / off.sum()
    return A.score(dark, kind, size, t)


def robust_line(dark, band, horizontal, maxw=14):
    """An axis line crossed by markers: for every column (horizontal) or row, the dark run in
    `band` (rows or columns) no wider than maxw, nearest the band's middle; a straight line is
    fitted to these centres, points more than 3 px off are dropped and the fit repeated. The
    extent is from the first to the last position that stays on the line.
    Returns (p0, slope, start, end, halfwidth): position = p0 + slope * along."""
    d = dark if horizontal else dark.T
    lo, hi = band
    mid = (lo + hi) / 2
    pos, cen, wid = [], [], []
    for c in range(d.shape[1]):
        best = None
        for a, b in A._runs(d[lo:hi, c]):
            if b - a <= maxw:
                m = lo + (a + b - 1) / 2
                if best is None or abs(m - mid) < abs(best[0] - mid):
                    best = (m, b - a)
        if best:
            pos.append(c)
            cen.append(best[0])
            wid.append(best[1])
    pos, cen, wid = np.array(pos, float), np.array(cen), np.array(wid, float)
    keep = np.ones(len(pos), bool)
    for _ in range(4):
        s, p0 = np.polyfit(pos[keep], cen[keep], 1)
        keep = np.abs(cen - (p0 + s * pos)) <= 3
    # extent: the longest run of kept positions with gaps under 40 px
    idx = np.nonzero(keep)[0]
    best, start = (idx[0], idx[0]), 0
    for i in range(1, len(idx) + 1):
        if i == len(idx) or pos[idx[i]] - pos[idx[i - 1]] > 40:
            if pos[idx[i - 1]] - pos[idx[start]] > pos[best[1]] - pos[best[0]]:
                best = (idx[start], idx[i - 1])
            start = i
    return float(p0), float(s), int(pos[best[0]]), int(pos[best[1]]), float(np.median(wid[keep])) / 2


class Panel:
    """Calibrated axes of one panel.

    ycols, xrows: search bands for the axis lines; yside: +1 if y ticks point right of the y axis;
    xside: -1 if x ticks point up from the x axis; ylabels/xlabels: the printed tick values, in
    order of increasing row (y) and column (x); min_len/max_len: tick length limits in px;
    yrows/xcols: optional limits along the axis lines.
    """

    def __init__(self, image, ycols, xrows, ylabels, xlabels, yside=1, xside=-1,
                 min_len=15, max_len=200, yrows=None, xcols=None, ylog=False, ypick=None, xpick=None,
                 robust=False):
        self.dark = A.dark_mask(image)
        d = self.dark
        if robust:   # axis lines crossed by markers (see robust_line)
            self.yc0, self.sv, self.yr_s, self.yr_e, self.yhw = robust_line(d, ycols, horizontal=False)
            self.xr0, self.sh, self.xc_s, self.xc_e, self.xhw = robust_line(d, xrows, horizontal=True)
        else:
            self.yc0, self.sv, self.yr_s, self.yr_e, self.yhw = A.vline(d, ycols, yrows)
            self.xr0, self.sh, self.xc_s, self.xc_e, self.xhw = A.hline(d, xrows, xcols)
        yt, xt = [], []
        L = []
        rows = list(range(self.yr_s - 6, self.yr_e + 7))
        for r in rows:
            c = int(round(self.ycol(r) + yside * (self.yhw + 3)))
            L.append(_runlen(d, r, c, 0, yside))
        L = np.array(L)
        for a, b in A._runs((L >= min_len) & (L < max_len)):
            if b - a <= 14:
                r = rows[0] + (a + b - 1) / 2
                yt.append(self.v(self.ycol(r), r))
        L = []
        cols = list(range(self.xc_s - 6, self.xc_e + 7))
        for c in cols:
            r = int(round(self.xrow(c) + xside * (self.xhw + 3)))
            L.append(_runlen(d, r, c, xside, 0))
        L = np.array(L)
        for a, b in A._runs((L >= min_len) & (L < max_len)):
            if b - a <= 14:
                c = cols[0] + (a + b - 1) / 2
                xt.append(self.u(c, self.xrow(c)))
        self.yticks_all, self.xticks_all = sorted(yt), sorted(xt)
        yt = [self.yticks_all[i] for i in ypick] if ypick is not None else self.yticks_all
        xt = [self.xticks_all[i] for i in xpick] if xpick is not None else self.xticks_all
        self.ylog = ylog
        yl = np.log10(np.array(ylabels, float)) if ylog else np.array(ylabels, float)
        self.ay, self.by, self.ymis = A.fit(yt, yl)
        self.ax, self.bx, self.xmis = A.fit(xt, np.array(xlabels, float))

    def u(self, c, r):
        return c - self.sv * r

    def v(self, c, r):
        return r - self.sh * c

    def ycol(self, r):
        return self.yc0 + self.sv * r

    def xrow(self, c):
        return self.xr0 + self.sh * c

    def X(self, c, r):
        return self.ax + self.bx * self.u(c, r)

    def Y(self, c, r):
        y = self.ay + self.by * self.v(c, r)
        return 10 ** y if self.ylog else y

    def row_of(self, y, c):
        """Row at column c (approximately) of data value y."""
        v = ((np.log10(y) if self.ylog else y) - self.ay) / self.by
        return v + self.sh * c

    def col_of(self, x, r):
        return (x - self.ax) / self.bx + self.sv * r

    def box(self):
        """(c0, r0, c1, r1) inside the axes."""
        return (self.yc0 + self.yhw + 4, self.yr_s, self.xc_e, self.xr0 + self.sh * self.xc_e - self.xhw - 4)


def markers(panel, kinds, want, thr, sep=None, box=None, exclude=(), margin=0.0, near=6):
    """Centres (col, row, score) of markers of kind `want`.

    kinds: {name: (template kind, size_px, thickness_px)} for every marker kind in the panel;
    want: the name to return; thr: score threshold; box: (c0, r0, c1, r1) to search, default the
    plot box; exclude: boxes to skip; margin: how much another kind's best score within `near` px
    may exceed this one's before the maximum is dropped."""
    d = panel.dark
    sc = {k: score(d, *v) for k, v in kinds.items()}
    kind, size, t = kinds[want]
    sep = sep or size * 0.8
    pts = A.peaks(sc[want], thr, sep, box or panel.box(), exclude)
    out = []
    for c, r, s in pts:
        rr, cc = int(round(r)), int(round(c))
        best = max((ndi.maximum_filter(sc[k][max(0, rr - near):rr + near + 1, max(0, cc - near):cc + near + 1],
                                       size=1).max() for k in sc if k != want), default=-1)
        if best <= s + margin:
            out.append((c, r, s))
    return out


def all_series(P, kinds, thr, exclude, near=6):
    """Markers of every kind in the panel: {kind: [(col, row, score)]}; thr: {kind: (threshold, margin)}."""
    return {k: markers(P, kinds, k, thr[k][0], exclude=exclude, margin=thr[k][1], near=near) for k in kinds}


def read_series(P, S, kinds, kind, note):
    """Readings of one kind; a marker closer than its size to a marker of another kind is
    flagged as overlapping (wider centring uncertainty)."""
    pts = sorted(S[kind], key=lambda p: P.X(p[0], p[1]))
    size = kinds[kind][1]
    others = [q for k, v in S.items() if k != kind for q in v]
    overlap = {i for i, p in enumerate(pts) if any(np.hypot(p[0] - q[0], p[1] - q[1]) < size for q in others)}
    return readings(P, pts, size, note, overlap)


def readings(panel, pts, size, note, overlap=()):
    """Readings with 95% intervals from marker centres; overlap: indices (in x order) of markers
    that touch another marker or a label, which get a wider centring uncertainty."""
    pts = sorted(pts, key=lambda p: panel.X(p[0], p[1]))
    res = []
    for i, (c, r, s) in enumerate(pts):
        loc = size / (2.0 if i in overlap else 4.0)
        x = panel.X(c, r)
        y = panel.Y(c, r)
        ey = abs(panel.by) * float(np.hypot(loc, panel.ymis))
        ex = abs(panel.bx) * float(np.hypot(loc, panel.xmis))
        if panel.ylog:
            yv = panel.ay + panel.by * panel.v(c, r)
            lo, hi = 10 ** (yv - ey), 10 ** (yv + ey)
        else:
            lo, hi = y - ey, y + ey
        res.append({"x": float(x), "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(c), float(r)],
                    "note": f"{note}; x +/- {ex:.2g}; score {s:.2f}" + ("; overlaps another mark" if i in overlap else "")})
    return res
