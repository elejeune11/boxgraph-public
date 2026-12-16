"""Shared helpers for the figure readings of moore1967 (scanned line drawings).

Calibration: the axis lines are the longest dark column and row of the crop
(their centre is the mean of the columns/rows whose dark count is within 15% of
the longest). Tick marks are short dark runs that start at the axis line and are
evenly spaced (boxgraph.digitize.regular_ticks); each caller matches them, in
order, to the printed tick labels it sees and fits value = a + b * pixel. The
misfit is the largest residual at the ticks.
"""
import numpy as np
from scipy import ndimage

from boxgraph.digitize import regular_ticks


def gray(image):
    return image.astype(float).mean(axis=2)


def dark(image, thr=128):
    return gray(image) < thr


def axis_col(d, c_range=None):
    cs = d.sum(axis=0).astype(float)
    if c_range is not None:
        m = np.zeros_like(cs)
        m[c_range[0]:c_range[1]] = cs[c_range[0]:c_range[1]]
        cs = m
    top = cs.max()
    idx = np.nonzero(cs >= 0.85 * top)[0]
    c0 = int(cs.argmax())
    idx = [i for i in idx if abs(i - c0) <= 6]
    return float(np.mean(idx)), min(idx), max(idx)


def axis_row(d, r_range=None):
    rs = d.sum(axis=1).astype(float)
    if r_range is not None:
        m = np.zeros_like(rs)
        m[r_range[0]:r_range[1]] = rs[r_range[0]:r_range[1]]
        rs = m
    top = rs.max()
    r0 = int(rs.argmax())
    idx = [i for i in np.nonzero(rs >= 0.85 * top)[0] if abs(i - r0) <= 6]
    return float(np.mean(idx)), min(idx), max(idx)


def _group(pos, maxlen=12):
    pos = sorted(pos)
    out, cur = [], []
    for p in pos + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            if len(cur) <= maxlen:
                out.append((cur[0] + cur[-1]) / 2.0)
            cur = []
        if p is not None:
            cur.append(p)
    return out


def run_len(v):
    n = 0
    k = 0
    while k < 3 and k < len(v) and not v[k]:
        k += 1
    while k + n < len(v) and v[k + n]:
        n += 1
    return n


def hticks(d, col_lo, col_hi, rows, side, lmin, lmax):
    """Rows of short horizontal ticks leaving a vertical axis whose dark columns are
    col_lo..col_hi, to the right (side=+1) or left (side=-1)."""
    pos = []
    for r in rows:
        line = d[r, col_hi + 1:] if side > 0 else d[r, :col_lo][::-1]
        n = run_len(line)
        if lmin <= n <= lmax:
            pos.append(r)
    return _group(pos)


def vticks(d, row_lo, row_hi, cols, side, lmin, lmax):
    pos = []
    for c in cols:
        line = d[row_hi + 1:, c] if side > 0 else d[:row_lo, c][::-1]
        n = run_len(line)
        if lmin <= n <= lmax:
            pos.append(c)
    return _group(pos)


def _longest(v):
    best, cur = 0, 0
    for x in v:
        cur = cur + 1 if x else 0
        best = max(best, cur)
    return best


def band_vticks(d, r_lo, r_hi, lmin, lmax, cols=None):
    """Columns whose longest vertical dark run inside rows r_lo..r_hi is lmin..lmax
    long: tick marks crossing or hanging from a (possibly tilted) horizontal axis."""
    cols = range(d.shape[1]) if cols is None else cols
    pos = [c for c in cols if lmin <= _longest(d[r_lo:r_hi, c]) <= lmax]
    return _group(pos)


def band_hticks(d, c_lo, c_hi, lmin, lmax, rows=None):
    """Rows whose longest horizontal dark run inside columns c_lo..c_hi is lmin..lmax."""
    rows = range(d.shape[0]) if rows is None else rows
    pos = [r for r in rows if lmin <= _longest(d[r, c_lo:c_hi]) <= lmax]
    return _group(pos)


def _robust_line(t, s):
    """Fit s = a + k t, dropping points more than 3 px off, twice."""
    t = np.asarray(t, float)
    s = np.asarray(s, float)
    keep = np.ones(len(t), bool)
    for _ in range(3):
        k, a = np.polyfit(t[keep], s[keep], 1)
        res = np.abs(s - (a + k * t))
        keep = res <= max(3.0, 2.5 * np.median(res[keep]))
    k, a = np.polyfit(t[keep], s[keep], 1)
    return a, k


class TiltedAxes:
    """Axis lines that are tilted or sheared in the scan.

    The y axis is the line c = ya + ys * r, fitted to the centre of the thin dark run
    nearest the column guess in each row of `y_rows`; the x axis is r = xa + xs * c,
    fitted the same way in each column of `x_cols`. A point is carried to the x axis
    along the y axis direction (its column there is u) and to the y axis along the x
    axis direction (its row there is v); tick positions are measured on the axes, so
    value = a + b * u (or v) is fitted on them."""

    def __init__(self, d, y_guess, y_rows, x_guess, x_cols, halfband=40, maxw=30):
        rr, cc = [], []
        for r in y_rows:
            seg = d[r, max(0, int(y_guess) - halfband): int(y_guess) + halfband]
            runs = [(a, b) for a, b in column_runs(seg) if b - a + 1 <= maxw]
            if runs:
                a, b = min(runs, key=lambda ab: abs((ab[0] + ab[1]) / 2 + int(y_guess) - halfband - y_guess))
                rr.append(r)
                cc.append((a + b) / 2 + max(0, int(y_guess) - halfband))
        self.ya, self.ys = _robust_line(rr, cc)
        rr, cc = [], []
        for c in x_cols:
            seg = d[max(0, int(x_guess) - halfband): int(x_guess) + halfband, c]
            runs = [(a, b) for a, b in column_runs(seg) if b - a + 1 <= maxw]
            if runs:
                a, b = min(runs, key=lambda ab: abs((ab[0] + ab[1]) / 2 + int(x_guess) - halfband - x_guess))
                cc.append(c)
                rr.append((a + b) / 2 + max(0, int(x_guess) - halfband))
        self.xa, self.xs = _robust_line(cc, rr)

    def ycol(self, r):
        return self.ya + self.ys * r

    def xrow(self, c):
        return self.xa + self.xs * c

    def u(self, c, r):
        t = (self.xa + self.xs * c - r) / (1 - self.xs * self.ys)
        return c + self.ys * t

    def v(self, c, r):
        s = (self.ya + self.ys * r - c) / (1 - self.ys * self.xs)
        return r + self.xs * s

    def to_px(self, u, v):
        """Pixel (column, row) of the point whose axis coordinates are u, v."""
        # c = u + ys * (r - xrow(u)) ; r = v + xs * (c - ycol(v)); solve the 2x2 system
        A = np.array([[1.0, -self.ys], [-self.xs, 1.0]])
        bvec = np.array([u - self.ys * self.xrow(u), v - self.xs * self.ycol(v)])
        c, r = np.linalg.solve(A, bvec)
        return float(c), float(r)

    def x_ticks(self, d, cols, below=True, lmin=35, lmax=140, start_tol=25):
        """Columns of ticks hanging from (below=True) or standing on the x axis."""
        pos = []
        for c in cols:
            ar = self.xrow(c)
            col = d[:, c]
            for a, b in column_runs(col):
                if below and a <= ar + start_tol and lmin <= b - ar <= lmax and b - a + 1 <= lmax + 2 * start_tol:
                    pos.append(c)
                    break
                if not below and b >= ar - start_tol and lmin <= ar - a <= lmax and b - a + 1 <= lmax + 2 * start_tol:
                    pos.append(c)
                    break
        return _group(pos, maxlen=30)

    def y_ticks(self, d, rows, left=True, lmin=30, lmax=120, start_tol=20):
        pos = []
        for r in rows:
            ac = self.ycol(r)
            for a, b in column_runs(d[r, :]):
                if left and b >= ac - start_tol and lmin <= ac - a <= lmax and b - a + 1 <= lmax + 2 * start_tol:
                    pos.append(r)
                    break
                if not left and a <= ac + start_tol and lmin <= b - ac <= lmax and b - a + 1 <= lmax + 2 * start_tol:
                    pos.append(r)
                    break
        return _group(pos, maxlen=30)


def label_ticks(pos, origin, step_value, sign=1.0, tol=0.1):
    """Number tick positions from the axis origin in steps of the printed label
    spacing. The pixel spacing is the median gap between neighbouring ticks; a
    candidate that does not fall within tol of a whole step is not a tick."""
    pos = sorted(pos)
    best, best_score = [], -1e9
    # try each distance from the origin as the spacing; score = candidates numbered
    # (each at a different whole step) minus half the steps skipped between them, so
    # a spacing too fine to leave the printed ticks consecutive loses
    for q in pos:
        for n in (1, 2, 3, 4):
            sp = abs(q - origin) / n
            if sp < 60:
                continue
            got = {}
            for p in pos:
                k = sign * (p - origin) / sp
                kk = int(round(k))
                if abs(k - kk) <= tol and (kk not in got or abs(k - kk) < got[kk][1]):
                    got[kk] = (p, abs(k - kk))
            if len(got) < 2:
                continue
            ks = sorted(got)
            span = ks[-1] - ks[0] + 1
            if ks[0] < 0 < ks[-1] and 0 not in got:
                span -= 1  # the origin itself need not carry a tick
            score = len(got) - 0.5 * (span - len(got))
            if score > best_score:
                best_score = score
                best = [(p, step_value * kk) for kk, (p, _) in got.items()]
    return sorted(best)


def fit(px, val):
    px = np.asarray(px, float)
    val = np.asarray(val, float)
    b, a = np.polyfit(px, val, 1)
    mis = float(np.max(np.abs(a + b * px - val))) if len(px) > 2 else 0.0
    return a, b, mis


def even(cands, **kw):
    return regular_ticks(list(cands), **kw)


def filled_disks(d, radius):
    """Centres of filled round markers: what survives an opening with a disk of
    0.6 x the marker radius (lines and lettering are thinner than that)."""
    rr = max(2, int(round(0.6 * radius)))
    y, x = np.ogrid[-rr:rr + 1, -rr:rr + 1]
    se = x * x + y * y <= rr * rr
    op = ndimage.binary_opening(d, structure=se)
    lab, n = ndimage.label(op)
    out = []
    for i in range(1, n + 1):
        rows, cols = np.nonzero(lab == i)
        out.append({"c": float(cols.mean()), "r": float(rows.mean()), "area": int(len(rows)),
                    "h": int(rows.max() - rows.min() + 1), "w": int(cols.max() - cols.min() + 1)})
    return out


def rings(d, rmin, rmax):
    """Centres of open round markers: enclosed holes whose area and shape match a
    circle interior of radius rmin..rmax."""
    filled = ndimage.binary_fill_holes(d)
    holes = filled & ~d
    lab, n = ndimage.label(holes)
    out = []
    for i in range(1, n + 1):
        rows, cols = np.nonzero(lab == i)
        h = rows.max() - rows.min() + 1
        w = cols.max() - cols.min() + 1
        a = len(rows)
        if not (2 * rmin <= h <= 2 * rmax and 2 * rmin <= w <= 2 * rmax):
            continue
        if max(h, w) > 1.4 * min(h, w):
            continue
        if a < 0.6 * np.pi * (h / 2) * (w / 2):
            continue
        out.append({"c": float(cols.mean()), "r": float(rows.mean()), "h": int(h), "w": int(w), "area": int(a)})
    return out


def column_runs(mask_col):
    """(start, end) of dark runs in a column."""
    v = np.asarray(mask_col, bool)
    out, i, n = [], 0, len(v)
    while i < n:
        if v[i]:
            j = i
            while j < n and v[j]:
                j += 1
            out.append((i, j - 1))
            i = j
        else:
            i += 1
    return out
