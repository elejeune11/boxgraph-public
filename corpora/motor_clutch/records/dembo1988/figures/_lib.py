"""Shared reading code for the figures of Dembo et al. 1988 (a scan, black ink on white).

Calibration, from the image:
- ink is a pixel darker than 128 (grey);
- the left axis is the leftmost group of columns whose longest vertical ink run is at least
  40% of the crop's height; the bottom axis is the lowest group of rows whose longest
  horizontal ink run is at least 40% of the crop's width;
- tick marks are found along each axis: rows (y) or columns (x) where a short ink run leaves the
  axis line, inward or outward, at least `tick_min` px long;
- the caller names the printed label of a tick by giving its approximate pixel position, as seen
  on the rendered crop; the nearest detected tick (within `snap` px) is used, so the position
  that enters the fit is the tick's own, found in the image;
- a straight line is fitted through the (tick position, label) pairs; its largest misfit, in px,
  widens every interval.

Curves are followed with boxgraph.digitize.trace from a seed found in the image: the k-th run of
ink from the top in the seed's column. Markers are found as described at each function.
"""

import numpy as np
from scipy import ndimage as ndi

from boxgraph.digitize import trace

INK = 128


def ink_of(image):
    return image[..., :3].astype(float).mean(axis=2) < INK


def runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    r = runs(v)
    return max((e - s for s, e in r), default=0)


def _merge(groups, gap=3):
    out = []
    for s, e in groups:
        if out and s - out[-1][1] <= gap:
            out[-1] = (out[-1][0], e)
        else:
            out.append((s, e))
    return out


def row_lengths(ink, spread=3):
    """Longest horizontal ink run of each row, with the ink smeared over +-spread rows so a line the
    scan tilts by a few px still counts as one long run."""
    sm = ndi.binary_dilation(ink, structure=np.ones((2 * spread + 1, 1), bool))
    return np.array([_longest(sm[r, :]) for r in range(ink.shape[0])])


def col_lengths(ink, spread=3):
    sm = ndi.binary_dilation(ink, structure=np.ones((1, 2 * spread + 1), bool))
    return np.array([_longest(sm[:, c]) for c in range(ink.shape[1])])


def left_axis(ink, which=0, frac=0.4):
    """Column range (c0, c1 exclusive) and row extent of the which-th long vertical line from the left
    (column groups a few px apart are one line: a scan's line drifts by a few px)."""
    H, W = ink.shape
    lens = col_lengths(ink)
    groups = _merge(runs(lens >= frac * H))
    c0, c1 = groups[which]
    rows = np.flatnonzero(ink[:, c0:c1].any(axis=1))
    best = max(runs(ink[:, c0:c1].any(axis=1)), key=lambda r: r[1] - r[0])
    return c0, c1, best[0], best[1]


def bottom_axis(ink, frac=0.4, which=-1):
    H, W = ink.shape
    lens = row_lengths(ink)
    groups = _merge(runs(lens >= frac * W))
    r0, r1 = groups[which]
    best = max(runs(ink[r0:r1, :].any(axis=0)), key=lambda r: r[1] - r[0])
    return r0, r1, best[0], best[1]


def _axis_runs(lines, lo, hi, tick_min):
    """For each line (a row crossing a vertical axis, or a column crossing a horizontal one, read
    from outside the plot inward), the ink run that overlaps [lo, hi] (the axis, allowing for a
    scan's skew of a few px) and where it ends: a tick where it ends at least tick_min px beyond
    where the axis line usually ends (a label glyph touching the axis from outside does not count)."""
    ends = []
    for v in lines:
        end = -1
        for s, e in runs(v):
            if end < 0 and s <= hi and e >= lo:
                end = e
            elif end >= 0 and s - end <= 10:  # a tick the scan has split from the axis by a few px
                end = e
            elif end >= 0:
                break
        ends.append(end)
    ends = np.array(ends)
    usual = float(np.median(ends[ends >= 0])) if (ends >= 0).any() else 0.0
    return ends >= usual + tick_min


def y_ticks(ink, c0, c1, rlo, rhi, tick_min, side="in"):
    """Centres of tick marks on a vertical axis occupying (about) columns c0:c1: rows where the ink
    run starting on the axis reaches at least tick_min px past the axis line (to the right if
    side == 'in', else to the left)."""
    W = ink.shape[1]
    reach = 4 * tick_min + 60
    pad = np.zeros((ink.shape[0], 25 + reach), bool)
    big = np.concatenate([pad, ink, pad], axis=1)  # so lines never run off the image
    o = pad.shape[1]
    if side == "in":
        lines = [big[r, o + c0 - 25: o + c1 + reach] for r in range(rlo, rhi)]
    else:
        lines = [big[r, o + c0 - reach: o + c1 + 25][::-1] for r in range(rlo, rhi)]
    flags = _axis_runs(lines, 13, c1 - c0 + 37, tick_min)
    return [rlo + (s + e - 1) / 2.0 for s, e in runs(flags) if e - s < 40]


def x_ticks(ink, r0, r1, clo, chi, tick_min, side="in"):
    """Centres of tick marks on a horizontal axis occupying (about) rows r0:r1: columns where the
    ink run starting on the axis reaches at least tick_min px past it (upward if side == 'in')."""
    reach = 4 * tick_min + 60
    pad = np.zeros((25 + reach, ink.shape[1]), bool)
    big = np.concatenate([pad, ink, pad], axis=0)
    o = pad.shape[0]
    if side == "in":
        lines = [big[o + r0 - reach: o + r1 + 25, c][::-1] for c in range(clo, chi)]
    else:
        lines = [big[o + r0 - 25: o + r1 + reach, c] for c in range(clo, chi)]
    flags = _axis_runs(lines, 13, r1 - r0 + 37, tick_min)
    return [clo + (s + e - 1) / 2.0 for s, e in runs(flags) if e - s < 40]


def snap_fit(ticks, labelled, snap=60):
    """labelled: [(approximate px, label value)]. Each label is matched to the nearest detected
    tick; returns (a, b, misfit_px, used) with value = a + b * px."""
    used = []
    for approx, val in labelled:
        if not ticks:
            raise RuntimeError("no ticks found")
        t = min(ticks, key=lambda p: abs(p - approx))
        if abs(t - approx) > snap:
            raise RuntimeError(f"no tick near {approx} for label {val}: ticks {ticks}")
        used.append((t, val))
    p = np.array([u[0] for u in used])
    v = np.array([u[1] for u in used], float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - (a + b * p)) / b))) if len(p) > 2 else 0.0
    return float(a), float(b), mis, used


class Axes:
    def __init__(self, ax, bx, mx, ay, by, my):
        self.ax, self.bx, self.mx, self.ay, self.by, self.my = ax, bx, mx, ay, by, my

    def col(self, x):
        return (x - self.ax) / self.bx

    def x(self, col):
        return self.ax + self.bx * col

    def y(self, row):
        return self.ay + self.by * row

    def row(self, y):
        return (y - self.ay) / self.by


def calibrate(ink, xlab, ylab, tick_min=25, yside="in", xside="in", axis_which=0):
    c0, c1, rt, rb = left_axis(ink, axis_which)
    r0, r1, cl, cr = bottom_axis(ink)
    yt = y_ticks(ink, c0, c1, rt, r0, tick_min, yside)
    xt = x_ticks(ink, r0, r1, c1, cr, tick_min, xside)
    ay, by, my, _ = snap_fit(yt, ylab)
    ax, bx, mx, _ = snap_fit(xt, xlab)
    A = Axes(ax, bx, mx, ay, by, my)
    A.frame = (c0, c1, r0, r1, rt, cr)
    A.yt, A.xt = yt, xt
    return A


def curve_mask(ink, A, margin=None, blank=()):
    """Ink inside the plot, with the axes, their ticks and any boxes in `blank` (c0, r0, c1, r1)
    removed."""
    c0, c1, r0, r1, rt, cr = A.frame
    m = ink.copy()
    margin = margin if margin is not None else 50
    m[:, : c1 + margin] = False
    m[r0 - margin:, :] = False
    for (a, b, c, d) in blank:
        m[int(b):int(d), int(a):int(c)] = False
    return m


def seed_run(mask, col, rank, rlo=0, rhi=None):
    col = int(round(col))
    rr = runs(mask[rlo:rhi, col])
    if not rr:
        raise RuntimeError(f"no ink in column {col}")
    rr = [(s + rlo, e + rlo) for s, e in rr]
    s, e = rr[rank - 1] if rank > 0 else rr[rank]
    return col, (s + e - 1) / 2.0


def read_traced(mask, A, at, seed_x, rank, note="", rlo=0, rhi=None, skip=()):
    """Follow the curve that is the rank-th run from the top at x = seed_x, and read it at `at`."""
    seeds = seed_x if isinstance(seed_x, (list, tuple)) else [(seed_x, rank)]
    path = {}
    for sx, rk in seeds:  # later seeds fill columns the earlier traces did not reach
        sc, sr = seed_run(mask, A.col(sx), rk, rlo, rhi)
        for c, v in trace(mask, (sc, sr)).items():
            if c not in path:
                path[c] = v
    out = []
    for x in at:
        c = int(round(A.col(x)))
        if c not in path:
            out.append({"x": x, "y": None, "note": "the traced curve does not reach this x"})
            continue
        centre, half, amb = path[c]
        if amb or any(abs(x - s) < 1e-9 for s in skip):
            out.append({"x": x, "y": None, "note": "the curve merges with another here"})
            continue
        y = A.y(centre)
        d = abs(A.by) * (half + 1.0 + A.my)
        out.append({"x": x, "y": y, "lo": y - d, "hi": y + d, "px": [c, centre],
                    "px_lo": centre + half + 1, "px_hi": centre - half - 1,
                    "note": f"traced from the run of ink of rank (x, rank from top) {seeds}; "
                            f"interval: half the line width + 1 px + misfit {A.my:.2f} px"})
    return out


def open_markers_at(ink, A, x, halfw, rlo, rhi, min_excess=None):
    """Markers centred near column col(x): the ink in a band of half-width halfw around the
    column, row by row, minus the mean ink of the two bands of the same width either side
    (a curve passing through contributes about equally to all three; a marker only to the middle).
    Rows with a positive excess form groups; each group with enough excess ink is one marker,
    centred at its excess-weighted mean row. Returned top to bottom."""
    c = int(round(A.col(x)))
    mid = ink[rlo:rhi, c - halfw: c + halfw + 1].sum(axis=1).astype(float)
    left = ink[rlo:rhi, c - 3 * halfw - 1: c - halfw].sum(axis=1).astype(float)
    right = ink[rlo:rhi, c + halfw + 1: c + 3 * halfw + 2].sum(axis=1).astype(float)
    ex = mid - 0.5 * (left + right)
    ex = ndi.uniform_filter1d(ex, 5)
    min_excess = min_excess if min_excess is not None else halfw * 4
    out = []
    for s, e in runs(ex > 2):
        w = ex[s:e]
        if w.sum() < min_excess or e - s < halfw // 2:
            continue
        r = rlo + s + float((np.arange(e - s) * w).sum() / w.sum())
        out.append((c, r, e - s))
    return out


def line_thickness(mask):
    """The commonest length of the vertical ink runs in the mask: the width of a near-flat line."""
    lens = []
    for c in range(0, mask.shape[1], 7):
        lens += [e - s for s, e in runs(mask[:, c])]
    return float(np.median(lens)) if lens else 3.0


def open_symbols_at(ink, A, x, halfw, rlo, rhi, t, keep=1.6, join=None):
    """Open symbols (squares, circles, triangles, diamonds, plus signs, crosses) near column col(x):
    in a band of half-width halfw, every vertical run of ink no longer than keep * t (the line width)
    is removed: these are the curves passing through, and the near-horizontal strokes of the symbols.
    What is left are the symbols' steep strokes; pieces closer than `join` px in rows are one symbol,
    centred at the middle of their row extent. Returned top to bottom as (col, row, height)."""
    c = int(round(A.col(x)))
    band = ink[rlo:rhi, c - halfw: c + halfw + 1].copy()
    for j in range(band.shape[1]):
        for s, e in runs(band[:, j]):
            if e - s <= keep * t:
                band[s:e, j] = False
    rows = np.flatnonzero(band.sum(axis=1) >= 2)
    join = join if join is not None else halfw
    out, start, prev = [], None, None
    for r in list(rows) + [None]:
        if start is not None and (r is None or r - prev > join):
            out.append((start, prev))
            start = None
        if r is None:
            break
        if start is None:
            start = r
        prev = r
    res = []
    for s, e in out:
        cols = np.flatnonzero(band[s:e + 1].any(axis=0))
        cc = c - halfw + (cols.min() + cols.max()) / 2.0
        res.append((float(cc), rlo + (s + e) / 2.0, int(e - s + 1)))
    return res


def marker_values(A, found, x, note):
    out = []
    for c, r, h in found:
        y = A.y(r)
        d = abs(A.by) * (0.25 * h + 2.0 + A.my)
        out.append({"x": x, "y": y, "lo": y - d, "hi": y + d, "px": [c, r],
                    "px_lo": r + 0.25 * h + 2, "px_hi": r - 0.25 * h - 2,
                    "note": note + f"; marker height {h} px; interval: a quarter of it + 2 px + misfit {A.my:.2f} px"})
    return out


def filled_blobs(ink, A, core_frac=0.5, min_r=None, region=None):
    """Filled markers: pixels whose distance to the nearest white pixel is above core_frac of the
    largest such distance in the plot (lines are thinner than markers). Local maxima of the
    distance, at least one marker radius apart, are the centres (overlapping markers give
    two). Returns [(col, row, radius)]."""
    m = ink.copy()
    c0, c1, r0, r1, rt, cr = A.frame
    m[:, : c1 + 5] = False
    m[r0 - 5:, :] = False
    if region is not None:
        a, b, c, d = region
        keep = np.zeros_like(m)
        keep[int(b):int(d), int(a):int(c)] = True
        m &= keep
    dt = ndi.distance_transform_edt(m)
    rmax = float(np.percentile(dt[dt > 0], 99.9)) if min_r is None else min_r
    thr = core_frac * rmax
    peaks = (dt == ndi.maximum_filter(dt, size=int(rmax) + 1)) & (dt >= thr)
    lab, n = ndi.label(peaks)
    cents = ndi.center_of_mass(peaks, lab, range(1, n + 1))
    vals = ndi.maximum(dt, lab, range(1, n + 1))
    pts = sorted(((float(c), float(r), float(v)) for (r, c), v in zip(cents, vals)), key=lambda t: -t[2])
    keep = []
    for p in pts:
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (0.8 * rmax) ** 2 for q in keep):
            keep.append(p)
    return keep, rmax
