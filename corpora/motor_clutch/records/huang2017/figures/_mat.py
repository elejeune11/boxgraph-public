"""Shared reading code for the MATLAB-drawn panels of the SI (Fig. S1B-C, S4, S7, S8, S9) and Fig. 3D.

Each panel has grey axis lines at the left and bottom with tick marks (outward or inward). The axes are
found as the lowest long horizontal and the leftmost long vertical dark line; the ticks as short dark
runs leaving the axis line, grouped column by column (row by row). The reading file names the values
of the ticks in order (labelled ticks and the unlabelled ticks between them, which are evenly spaced);
the number of ticks found must equal the number of values, and the fit misfit is reported. A
logarithmic axis is calibrated on the decades.
"""

import math
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fig2 import _runs  # noqa: E402

from boxgraph.digitize import regular_ticks  # noqa: E402


def dark(im, level=170):
    g = im.mean(axis=2)
    spread = im.max(axis=2) - im.min(axis=2)
    return (g < level) & (spread < 40)


def run_len(v):
    """Length of the dark run at the start of v (allowing one light pixel at the start)."""
    k = 0
    while k < 2 and k < len(v) and not v[k]:
        k += 1
    n = 0
    while k + n < len(v) and v[k + n]:
        n += 1
    return n


def longest(v):
    r = _runs(v)
    return max(r, key=lambda t: t[1] - t[0]) if r else (0, 0)


class Scale:
    def __init__(self, px, vals, log=False):
        self.log = log
        u = np.log10(vals) if log else np.asarray(vals, float)
        px = np.asarray(px, float)
        self.b, self.a = np.polyfit(px, u, 1)
        self.misfit_px = float(np.max(np.abs((u - self.a) / self.b - px)))

    def value(self, p):
        u = self.a + self.b * p
        return 10.0 ** u if self.log else u

    def px(self, v):
        u = math.log10(v) if self.log else v
        return (u - self.a) / self.b


def _groups(lengths, lo, hi, max_w):
    ok = (lengths >= lo) & (lengths <= hi)
    g = [(s + e - 1) / 2 for s, e in _runs(ok) if e - s <= max_w]
    # a tick at the corner can be split by the other axis line: merge marks closer than 30 px
    out = []
    for p in g:
        if out and p - out[-1][-1] < 30:
            out[-1].append(p)
        else:
            out.append([p])
    return [sum(m) / len(m) for m in out]


def axes(im, x_ticks, y_ticks, x_log=False, y_log=False, level=170, min_tick=12, max_tick=160):
    blk = dark(im, level)
    H, W = blk.shape
    # x axis: the lowest row with dark pixels over 40% of the width (curves drawn over the axis line break
    # it, so its extent is that of its long runs)
    def extent(v):
        long = [(s, e) for s, e in _runs(v) if e - s > 60]
        return (min(s for s, _ in long), max(e for _, e in long)) if long else (0, 0)

    rows = [r for r in range(H) if blk[r].sum() > 0.4 * W]
    if not rows:
        raise ValueError("no x axis line")
    xr1 = max(rows)
    xr0 = xr1
    while xr0 - 1 in rows:
        xr0 -= 1
    xs, xe = extent(blk[xr1])
    # y axis: the leftmost column with dark pixels over 40% of the height
    cols = [c for c in range(W) if blk[:, c].sum() > 0.4 * H]
    if not cols:
        raise ValueError("no y axis line")
    yc0 = min(cols)
    yc1 = yc0
    while yc1 + 1 in cols:
        yc1 += 1
    ys, ye = extent(blk[:, yc0])
    # x ticks: outward (below) or inward (above), whichever side has the expected number
    out = np.array([run_len(blk[xr1 + 1:, c]) for c in range(W)])
    inn = np.array([run_len(blk[:xr0][::-1, c]) for c in range(W)])
    cand = []
    for lens in (out, inn):
        lens = lens.copy()
        lens[:max(0, xs - 3)] = 0
        lens[xe + 3:] = 0
        cand.append(_groups(lens, min_tick, max_tick, 40))
    xt = next((c for c in cand if len(c) == len(x_ticks)), None)
    if xt is None:
        raise ValueError(f"x ticks: found {[len(c) for c in cand]} (out, in) at {[[round(v) for v in c] for c in cand]}, "
                         f"expected {len(x_ticks)}")
    left = np.array([run_len(blk[r, :yc0][::-1]) for r in range(H)])
    right = np.array([run_len(blk[r, yc1 + 1:]) for r in range(H)])
    cand = []
    for lens in (left, right):
        lens = lens.copy()
        lens[:max(0, ys - 3)] = 0
        lens[ye + 3:] = 0
        lens[xr0 - 3:] = 0 if lens is right else lens[xr0 - 3:]
        cand.append(_groups(lens, min_tick, max_tick, 40))
    # a dashed reference line leaving the axis looks like a tick: if the count is off, keep the largest
    # evenly spaced subset of the marks
    cand += [regular_ticks(c) for c in cand]
    yt = next((c for c in cand if len(c) == len(y_ticks)), None)
    if yt is None:
        raise ValueError(f"y ticks: found {[len(c) for c in cand]} (left, right) at {[[round(v) for v in c] for c in cand]}, "
                         f"expected {len(y_ticks)}")
    xa = Scale(sorted(xt), sorted(x_ticks), x_log)
    ya = Scale(sorted(yt, reverse=True), sorted(y_ticks), y_log)
    cal = f"x ticks misfit {xa.misfit_px:.1f} px, y ticks misfit {ya.misfit_px:.1f} px"
    return dict(blk=blk, xa=xa, ya=ya, x_row=(xr0, xr1), y_col=(yc0, yc1), box=(yc1 + 1, ys, xe, xr0), cal=cal)


COLOURS = {
    "red": lambda im: (im[..., 0] > 180) & (im[..., 1] < 110) & (im[..., 2] < 110),
    # the blue survival line of Fig. S1 (about 0, 114, 189)
    "blue": lambda im: (im[..., 2] > 150) & (im[..., 2] - im[..., 0] > 80) & (im[..., 1] < 170),
}


def plot_mask(A, mask, margin=6):
    c0, r0, c1, r1 = A["box"]
    keep = np.zeros(mask.shape, bool)
    keep[r0:r1 - margin + 1, c0 + margin:c1 + 1] = True
    return mask & keep


def read_curve(image, at, x_ticks, y_ticks, colour, x_log=False, y_log=False, margin=6):
    im = image[..., :3].astype(int)
    A = axes(im, x_ticks, y_ticks, x_log, y_log)
    xa, ya = A["xa"], A["ya"]
    mask = plot_mask(A, COLOURS[colour](im) if isinstance(colour, str) else colour(im), margin)
    out = []
    for x in at:
        c = int(round(xa.px(x)))
        runs = _runs(mask[:, max(0, c - 1):c + 2].any(axis=1))
        if not runs:
            out.append({"x": x, "y": None, "note": f"no {colour} pixels in this column"})
            continue
        s, e = max(runs, key=lambda r: r[1] - r[0])
        row = (s + e - 1) / 2
        half = (e - s) / 2 + 1.0 + ya.misfit_px
        a, b = _runs(mask[:, max(0, c - 8)]), _runs(mask[:, min(mask.shape[1] - 1, c + 8)])
        slope = 0.0
        if a and b:
            a, b = max(a, key=lambda r: r[1] - r[0]), max(b, key=lambda r: r[1] - r[0])
            slope = abs((b[0] + b[1]) - (a[0] + a[1])) / 2 / 16
        half += slope * (1.0 + xa.misfit_px)
        y = float(ya.value(row))
        lo, hi = sorted((float(ya.value(row + half)), float(ya.value(row - half))))
        note = f"{colour} line {e - s} px thick; {A['cal']}"
        if len(runs) > 1:
            note += f"; {len(runs)} runs in the column, the thickest read"
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(c), float(row)],
                     "px_lo": float(row - half), "px_hi": float(row + half), "note": note})
    return out


def read_rings(image, x_ticks, y_ticks, r_min=15, r_max=45, level=170, exclude_area=40000):
    """Open circles drawn in the axes' grey: the dark mask with its holes filled, opened with a disc a
    little smaller than the circles (which removes dashes and thin lines), then each round blob of
    circle size. Larger dark shapes (the rose-plot insets of Fig. 3D) are removed first."""
    im = image[..., :3].astype(int)
    A = axes(im, x_ticks, y_ticks)
    xa, ya = A["xa"], A["ya"]
    blk = plot_mask(A, dark(im, level), 12)
    lab, n = ndi.label(ndi.binary_fill_holes(blk))
    sizes = ndi.sum(np.ones_like(lab), lab, index=np.arange(1, n + 1))
    big = np.isin(lab, 1 + np.flatnonzero(sizes > exclude_area))
    # the ring's size is measured on the clean circles: each one's hole (the white disc inside the ring)
    holes = ndi.binary_fill_holes(blk) & ~blk & ~ndi.binary_dilation(big, iterations=8)
    lab, n = ndi.label(holes)
    objs = ndi.find_objects(lab)
    hs = [sl[0].stop - sl[0].start for sl in objs if abs((sl[0].stop - sl[0].start) - (sl[1].stop - sl[1].start)) <= 2]
    if not hs:
        return []
    r_in = np.median(hs) / 2
    # then every ring is found by matching a ring template (inner radius r_in, ring 10 px) to the dark mask,
    # which a dash crossing the ring does not hide; the inside must be mostly white
    from scipy.signal import fftconvolve
    R = int(r_in + 14)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.hypot(yy, xx)
    ring = ((d >= r_in + 1) & (d <= r_in + 9)).astype(float)
    inner = (d <= r_in - 3).astype(float)
    mask = blk & ~ndi.binary_dilation(big, iterations=8)
    m = mask.astype(float)
    ring_score = fftconvolve(m, ring[::-1, ::-1], mode="same") / ring.sum()
    inner_dark = fftconvolve(m, inner[::-1, ::-1], mode="same") / inner.sum()
    good = (ring_score > 0.85) & (inner_dark < 0.4)
    peaks = good & (ring_score == ndi.maximum_filter(ring_score, size=int(r_in)))
    lab, n = ndi.label(ndi.binary_dilation(peaks, iterations=2))
    out = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        rr, cc = np.nonzero((lab[sl] == i + 1) & peaks[sl])
        r, c = rr.mean() + sl[0].start, cc.mean() + sl[1].start
        h = w = int(2 * (r_in + 9))
        dpx = 2.0 + ya.misfit_px
        lo, hi = sorted((float(ya.value(r + dpx)), float(ya.value(r - dpx))))
        out.append({"x": float(xa.value(c)), "y": float(ya.value(r)), "lo": lo, "hi": hi, "px": [float(c), float(r)],
                    "px_lo": float(r - dpx), "px_hi": float(r + dpx),
                    "note": f"open circle, ring template {w} px across (inner radius {r_in:.1f} px); {A['cal']}"})
    return sorted(out, key=lambda p: p["x"])


def read_markers(image, x_ticks, y_ticks, colour, x_log=False, y_log=False, min_area=200, margin=0):
    """Filled markers (squares) of one colour, each read at the centre of its blob."""
    im = image[..., :3].astype(int)
    A = axes(im, x_ticks, y_ticks, x_log, y_log)
    xa, ya = A["xa"], A["ya"]
    mask = plot_mask(A, COLOURS[colour](im) if isinstance(colour, str) else colour(im), margin)
    lab, n = ndi.label(mask)
    out = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        area = int((lab[sl] == i + 1).sum())
        if area < min_area:
            continue
        rr, cc = np.nonzero(lab[sl] == i + 1)
        r = rr.mean() + sl[0].start
        c = cc.mean() + sl[1].start
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        dpx = 1.0 + ya.misfit_px + abs(h - w) / 2
        lo, hi = sorted((float(ya.value(r + dpx)), float(ya.value(r - dpx))))
        out.append({"x": float(xa.value(c)), "y": float(ya.value(r)), "lo": lo, "hi": hi, "px": [float(c), float(r)],
                    "px_lo": float(r - dpx), "px_hi": float(r + dpx),
                    "note": f"marker {w} x {h} px; {A['cal']}"})
    return sorted(out, key=lambda p: p["x"])
