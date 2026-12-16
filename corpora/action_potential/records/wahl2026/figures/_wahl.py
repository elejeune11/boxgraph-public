"""Shared helpers for the wahl2026 figure readings (vector figures rendered at high dpi).

Axis calibration: the x axis is the longest dark horizontal line in the lower part of
the image, the y axis the longest dark vertical line in the left part; tick marks are
short dark runs sticking out of the axis line on the outside. The tick positions are
matched, in order, to the printed tick labels passed in (the only values typed in).
"""
from __future__ import annotations

import numpy as np

from boxgraph.digitize import Axis


def dark_mask(img, thr=90):
    return img.astype(float).mean(axis=2) < thr


def _runs(v):
    """(start, end) of runs of True in a 1-D boolean array."""
    out, s = [], None
    for i, x in enumerate(list(v) + [False]):
        if x and s is None:
            s = i
        elif not x and s is not None:
            out.append((s, i))
            s = None
    return out


def _longest(v):
    rs = _runs(v)
    return max(rs, key=lambda r: r[1] - r[0]) if rs else (0, 0)


def x_axis(d, region=None):
    """Rows (top, bottom) of the x axis line and its column extent, in region (r0, r1, c0, c1)."""
    r0, r1, c0, c1 = region or (0, d.shape[0], 0, d.shape[1])
    best = []
    for r in range(r0, r1):
        s, e = _longest(d[r, c0:c1])
        best.append((e - s, r, s + c0, e + c0))
    L = max(b[0] for b in best)
    rows = [b for b in best if b[0] >= 0.9 * L]
    # the lowest group of long rows
    bottom = max(b[1] for b in rows)
    grp = [b for b in rows if bottom - b[1] <= 12]
    return min(b[1] for b in grp), max(b[1] for b in grp), min(b[2] for b in grp), max(b[3] for b in grp)


def y_axis(d, region=None):
    r0, r1, c0, c1 = region or (0, d.shape[0], 0, d.shape[1])
    best = []
    for c in range(c0, c1):
        s, e = _longest(d[r0:r1, c])
        best.append((e - s, c, s + r0, e + r0))
    L = max(b[0] for b in best)
    cols = [b for b in best if b[0] >= 0.9 * L]
    left = min(b[1] for b in cols)
    grp = [b for b in cols if b[1] - left <= 12]
    return min(b[1] for b in grp), max(b[1] for b in grp), min(b[2] for b in grp), max(b[3] for b in grp)


def _group(pos):
    groups, cur = [], []
    for p in sorted(pos) + [None]:
        if cur and (p is None or p != cur[-1] + 1):
            groups.append((cur[0] + cur[-1]) / 2 + 0.5)
            cur = []
        if p is not None:
            cur.append(p)
    return groups


def x_ticks(d, xa, min_len=8, max_len=60, side="below"):
    top, bot, c0, c1 = xa
    pos = []
    for c in range(c0, c1):
        if side == "below":
            col = d[bot + 1: bot + 1 + max_len + 5, c]
        else:
            col = d[max(top - max_len - 5, 0): top, c][::-1]
        n = 0
        while n < len(col) and col[n]:
            n += 1
        if min_len <= n <= max_len:
            pos.append(c)
    return [g for g in _group(pos)]


def y_ticks(d, ya, min_len=8, max_len=60, side="left"):
    left, right, r0, r1 = ya
    pos = []
    for r in range(r0, r1 + 1):
        if side == "left":
            row = d[r, max(left - max_len - 5, 0): left][::-1]
        else:
            row = d[r, right + 1: right + 1 + max_len + 5]
        n = 0
        while n < len(row) and row[n]:
            n += 1
        if min_len <= n <= max_len:
            pos.append(r)
    return [g for g in _group(pos)]


def axis_from(ticks, labels, scale="linear", first=0):
    """Match the tick positions (in order) to the printed labels, starting at tick `first`."""
    t = list(ticks)[first: first + len(labels)]
    if len(t) != len(labels):
        raise ValueError(f"found {len(ticks)} ticks {ticks}, need {len(labels)} from {first}")
    return Axis(scale, list(zip(t, labels)))


def misfit_value(axis):
    """The calibration misfit, in axis units (at least half a pixel)."""
    return max(axis.residual_px, 0.5) * abs(axis.b)


def read_disk_markers(img, xax, yax, at, rgb, radius, others, tol=30, rows=None, min_visible=0.15, note=""):
    """Filled round markers of one colour, centred on the columns of the x positions `at`.

    For each candidate row r on that column, the disk of the marker radius centred at
    (column, r) is examined: pixels of this colour count for it, pixels of none of the
    plotted colours (`rgb` and `others`: paper, shaded bands, legend text) count against
    it, and pixels of another plotted colour are ignored (another marker or line may
    be drawn on top). The centre is the row where the share of this colour among the
    disk's non-ignored pixels is largest; the interval spans the rows within 0.02 of
    that share, plus a pixel and the calibration misfit. A marker of which less than
    `min_visible` of the disk shows is reported as hidden.
    """
    from scipy.ndimage import correlate1d

    m = color_mask(img, rgb, tol)
    any_plot = m.copy()
    for o in others:
        any_plot |= color_mask(img, o, tol)
    bg = ~any_plot
    H = m.shape[0]
    r0, r1 = rows if rows is not None else (0, H)
    R = int(radius)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    disk = (yy ** 2 + xx ** 2) <= radius ** 2
    area = disk.sum()
    mis = misfit_value(yax)
    out = []
    for x in at:
        cx = int(round(xax.to_pixel(x) - 0.5))
        c0, c1 = cx - R, cx + R + 1
        own = np.zeros(H)
        bad = np.zeros(H)
        for k in range(2 * R + 1):
            col_w = disk[:, k].astype(float)
            own += correlate1d(m[:, c0 + k].astype(float), col_w, mode="constant")
            bad += correlate1d(bg[:, c0 + k].astype(float), col_w, mode="constant")
        valid = np.zeros(H, bool)
        valid[max(r0 + R, 0):min(r1 - R, H)] = True
        share = np.where(valid & (own >= min_visible * area), own / np.maximum(own + bad, 1), 0.0)
        if share.max() < 0.9:
            out.append({"x": x, "y": None, "note": f"marker hidden under other colours (best share {share.max():.2f}) {note}".strip()})
            continue
        # among rows where the disk shows no paper (share near 1), the centre is where the
        # disk takes in the most of this colour: the whole visible part of the marker
        ok = share >= 0.9
        ownok = np.where(ok, own, -1)
        ib = int(np.argmax(ownok))
        best = share[ib]
        good = set(np.flatnonzero(ok & (own >= own[ib] - 0.02 * area)).tolist())
        lo_r, hi_r = ib, ib
        while lo_r - 1 in good:
            lo_r -= 1
        while hi_r + 1 in good:
            hi_r += 1
        r = (lo_r + hi_r) / 2 + 0.5
        y = yax.to_value(r)
        ya, yb = yax.to_value(lo_r - 0.5), yax.to_value(hi_r + 1.5)
        lo, hi = min(ya, yb) - mis, max(ya, yb) + mis
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [cx + 0.5, r],
                    "px_lo": lo_r - 0.5, "px_hi": hi_r + 1.5,
                    "note": f"marker centre; {own[ib] / area:.0%} of the disk visible, share {best:.2f} {note}".strip()})
    return out


def color_mask(img, rgb, tol=40):
    diff = img.astype(float) - np.array(rgb, dtype=float)
    return np.sqrt((diff ** 2).sum(axis=2)) < tol
