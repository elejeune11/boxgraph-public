"""Shared calibration for the ruled figures of cole1960 (Figs. 2 and 7).

The scans are tilted by a fraction of a degree. The tilt k is found as the small
rotation that makes the frame's longest vertical line sharpest in a column
projection of the dark pixels; every pixel (column c, row r) is then given the
rotated coordinates u = c - k r (constant along a vertical rule) and
v = r + k c (constant along a horizontal rule). Rules are the narrow peaks of the
dark-pixel projections on u and on v: a peak counts as a rule when it holds at
least `min_frac` of the longest one and the projection a few pixels to either side
is low (text and curves give broad, low peaks). Callers match the rules, in order,
to the printed axis labels and fit value = a + b * u (or v), on log10 for log axes;
the misfit is the largest residual at the rules.
"""
import numpy as np


def dark_mask(image, thr=None):
    g = image.astype(float).mean(axis=2)
    if thr is None:
        paper = float(np.percentile(g, 90))
        ink = float(np.percentile(g, 0.5))
        thr = (paper + ink) / 2
    return g < thr


def find_tilt(mask, kmax=0.02, step=0.00025):
    rr, cc = np.nonzero(mask)
    best = (-1, 0.0)
    for k in np.arange(-kmax, kmax + step / 2, step):
        u = np.round(cc - k * rr).astype(int)
        u -= u.min()
        h = np.bincount(u)
        if h.max() > best[0]:
            best = (int(h.max()), float(k))
    return best[1]


def rules(mask, k, axis, min_frac=0.35, side=8, rows=None, cols=None):
    """Positions (u for axis='u', v for axis='v') of straight rules, sub-pixel."""
    m = mask.copy()
    if rows is not None:
        m[: rows[0]] = False
        m[rows[1]:] = False
    if cols is not None:
        m[:, : cols[0]] = False
        m[:, cols[1]:] = False
    rr, cc = np.nonzero(m)
    w = cc - k * rr if axis == "u" else rr + k * cc
    off = int(np.floor(w.min())) - 1
    h = np.bincount(np.round(w - off).astype(int))
    top = h.max()
    peaks = []
    for i in range(1, len(h) - 1):
        if h[i] >= min_frac * top and h[i] == h[max(0, i - 3): i + 4].max():
            lo = h[max(0, i - side - 4): max(0, i - side)].max(initial=0)
            hi = h[i + side: i + side + 4].max(initial=0)
            if max(lo, hi) < 0.25 * h[i]:
                seg = np.arange(max(0, i - 4), min(len(h), i + 5))
                wts = h[seg].astype(float)
                peaks.append(float((seg * wts).sum() / wts.sum()) + off)
    # merge peaks closer than 6 px
    out = []
    for p in sorted(peaks):
        if out and p - out[-1] < 6:
            out[-1] = (out[-1] + p) / 2
        else:
            out.append(p)
    return out


def lines(mask, axis, kmax=0.015, step=0.0005, min_count=300, side=8):
    """Straight rules, each with its own slope (the scans are sheared as well as tilted).

    axis='v': vertical rules, column = p + s * row. axis='h': horizontal rules,
    row = p + s * column. For every slope s on a grid the dark pixels are projected
    along it; a rule is a peak of that projection, narrow (low a few pixels to either
    side), holding at least min_count pixels, and the best over neighbouring slopes.
    Returns [(p, s, count)] sorted by p."""
    rr, cc = np.nonzero(mask)
    a, b = (cc, rr) if axis == "v" else (rr, cc)
    ks = np.arange(-kmax, kmax + step / 2, step)
    off = int(np.floor(min(a.min() - kmax * b.max(), a.min() + kmax * b.min()))) - 20
    n = int(a.max() + kmax * b.max()) - off + 40
    hs = np.zeros((len(ks), n))
    for i, s in enumerate(ks):
        p = np.round(a - s * b - off).astype(int)
        hs[i] = np.bincount(p, minlength=n)[:n]
    found = []
    for i in range(len(ks)):
        h = hs[i]
        for j in range(side + 4, n - side - 4):
            if h[j] < min_count or h[j] < h[j - 3: j + 4].max():
                continue
            if min(h[j - side - 4: j - side].max(), h[j + side: j + side + 4].max()) > 0.25 * h[j]:
                continue
            # best over neighbouring slopes and positions
            i0, i1 = max(0, i - 4), min(len(ks), i + 5)
            if h[j] < hs[i0:i1, j - 3: j + 4].max():
                continue
            seg = np.arange(j - 4, j + 5)
            w = h[seg]
            found.append((float((seg * w).sum() / w.sum()) + off, float(ks[i]), float(h[j])))
    found.sort()
    out = []
    for f in found:
        if out and f[0] - out[-1][0] < 8:
            if f[2] > out[-1][2]:
                out[-1] = f
        else:
            out.append(f)
    return out


def at_row(line, r):
    """Column of a vertical rule at row r (or row of a horizontal rule at column r)."""
    return line[0] + line[1] * r


def fit(px, val, log=False):
    px = np.asarray(px, float)
    y = np.log10(val) if log else np.asarray(val, float)
    b, a = np.polyfit(px, y, 1)
    mis = float(np.max(np.abs(a + b * px - y)))
    return a, b, mis


def to_uv(c, r, k):
    return c - k * r, r + k * c


def to_cr(u, v, k):
    # inverse of u = c - k r, v = r + k c
    d = 1 + k * k
    c = (u + k * v) / d
    r = (v - k * u) / d
    return c, r


def runs(v):
    out = []
    i, n = 0, len(v)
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
