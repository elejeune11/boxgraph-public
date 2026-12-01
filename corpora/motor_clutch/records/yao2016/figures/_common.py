"""Shared reading code for the figures of this record (Yao et al. 2016).

Everything is found in the rendered crop:
- axis lines: the longest dark vertical line on the left (y axis) and the longest dark horizontal
  line at the bottom (x axis), as runs of nearly black columns and rows;
- tick marks: short dark runs standing perpendicular to an axis line, on either side of it; their
  centres are matched in order to the printed labels given by the caller, and a straight line
  (linear or log10) is fitted through them; the largest tick misfit in pixels is reported;
- colours: a pixel belongs to a series when it lies within `tol` (RGB distance) of the series colour.
Pixel coordinates are array indices (row, column); a pixel's centre is its index.
"""

import math

import numpy as np
from scipy import ndimage, signal


def runs(v):
    """(start, end) of the runs of True in a 1-d boolean array, end exclusive."""
    v = np.concatenate([[False], np.asarray(v, bool), [False]])
    d = np.diff(v.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def dark_mask(img, thr=110):
    return img.max(axis=2) < thr


def color_mask(img, rgb, tol=60.0):
    d = np.sqrt(((img.astype(float) - np.array(rgb, float)) ** 2).sum(axis=2))
    return d < tol


class Cal:
    """A fitted axis: value = a + b * pixel (in log10 for a log axis)."""

    def __init__(self, px, labels, scale="linear"):
        self.scale = scale
        u = np.log10(labels) if scale == "log10" else np.asarray(labels, float)
        self.px = np.asarray(px, float)
        self.b, self.a = np.polyfit(self.px, u, 1)
        self.misfit = float(np.max(np.abs(self.px - (u - self.a) / self.b)))

    def val(self, p):
        u = self.a + self.b * p
        return 10.0 ** u if self.scale == "log10" else u

    def pix(self, v):
        u = math.log10(v) if self.scale == "log10" else v
        return (u - self.a) / self.b

    def __repr__(self):
        return f"ticks at {np.round(self.px, 1).tolist()}, misfit {self.misfit:.2f} px"


def axis_lines(dark, frac=0.5):
    """Columns (first, last) of the left vertical axis line and rows (first, last) of the bottom
    horizontal axis line."""
    cs = dark.sum(axis=0)
    rs = dark.sum(axis=1)
    vr = runs(cs > frac * cs.max())
    hr = runs(rs > frac * rs.max())
    (c0, c1), (r0, r1) = vr[0], hr[-1]
    return (c0, c1 - 1), (r0, r1 - 1)


def _tick_lengths_y(dark, c0, c1, rows):
    out = np.zeros(dark.shape[0])
    W = dark.shape[1]
    for r in rows:
        c = c1 + 1
        while c < W and dark[r, c]:
            c += 1
        right = c - (c1 + 1)
        c = c0 - 1
        while c >= 0 and dark[r, c]:
            c -= 1
        left = (c0 - 1) - c
        out[r] = max(right, left)
    return out


def _tick_lengths_x(dark, r0, r1, cols):
    out = np.zeros(dark.shape[1])
    H = dark.shape[0]
    for c in cols:
        r = r0 - 1
        while r >= 0 and dark[r, c]:
            r -= 1
        up = (r0 - 1) - r
        r = r1 + 1
        while r < H and dark[r, c]:
            r += 1
        down = r - (r1 + 1)
        out[c] = max(up, down)
    return out


def ticks_y(dark, ycol, xrow, min_len, max_len=None, skip=None):
    """Centres (rows) of tick marks on the y axis line at columns ycol, bottom first."""
    c0, c1 = ycol
    lw = c1 - c0 + 1
    rows_on = np.where(dark[:, c0:c1 + 1].mean(axis=1) > 0.8)[0]
    skip = 3 * lw if skip is None else skip
    rows = [r for r in rows_on if r < xrow[0] - skip]
    tl = _tick_lengths_y(dark, c0, c1, rows)
    on = tl > min_len
    if max_len is not None:
        on &= tl < max_len
    t = [(s + e - 1) / 2.0 for s, e in runs(on) if e - s <= 3 * lw]
    return sorted(t, reverse=True)


def ticks_x(dark, xrow, ycol, min_len, max_len=None, skip=None):
    """Centres (columns) of tick marks on the x axis line at rows xrow, left first."""
    r0, r1 = xrow
    lw = r1 - r0 + 1
    cols_on = np.where(dark[r0:r1 + 1, :].mean(axis=0) > 0.8)[0]
    skip = 3 * lw if skip is None else skip
    cols = [c for c in cols_on if c > ycol[1] + skip]
    tl = _tick_lengths_x(dark, r0, r1, cols)
    on = tl > min_len
    if max_len is not None:
        on &= tl < max_len
    return [(s + e - 1) / 2.0 for s, e in runs(on) if e - s <= 3 * lw]


def calibrate(img, xlabels, ylabels, xscale="linear", yscale="linear", min_len=None, dark_thr=110,
              x_first=0, y_first=0, max_len=None, frac=0.5):
    """Find the axis lines and ticks and fit both axes. `x_first`/`y_first` skip that many found ticks
    at the start (left / bottom) before matching labels in order."""
    dark = dark_mask(img, dark_thr)
    ycol, xrow = axis_lines(dark, frac)
    lw = max(ycol[1] - ycol[0] + 1, xrow[1] - xrow[0] + 1)
    ml = 1.5 * lw if min_len is None else min_len
    yt = ticks_y(dark, ycol, xrow, ml, max_len)[y_first:y_first + len(ylabels)]
    xt = ticks_x(dark, xrow, ycol, ml, max_len)[x_first:x_first + len(xlabels)]
    if len(yt) != len(ylabels) or len(xt) != len(xlabels):
        raise RuntimeError(f"found y ticks {np.round(yt).tolist()} for {ylabels}, "
                           f"x ticks {np.round(xt).tolist()} for {xlabels}")
    return {"x": Cal(xt, xlabels, xscale), "y": Cal(yt, ylabels, yscale), "ycol": ycol, "xrow": xrow,
            "lw": lw, "dark": dark}


def cal_note(cal):
    return f"x axis {cal['x']}; y axis {cal['y']}"


# --------------------------------------------------------------------------- open circles

def ring_kernel(R, half_width):
    n = int(math.ceil(R + half_width + 1))
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    rr = np.hypot(yy, xx)
    k = (np.abs(rr - R) <= half_width).astype(float)
    return k / k.sum()


def find_rings(own, occluder, R, half_width=1.0, thr=0.9, own_min=0.45, min_sep=7, box=None, dilate=1):
    """Open circles of radius R (stroke centre line) drawn in the `own` colour mask. Both masks are
    first dilated by `dilate` px, so a ring a pixel off its stroke still lies on it. A ring scores
    the fraction of its annulus on its own colour plus the fraction hidden under an occluder
    (lines or marks of other colours drawn over it). The score is smoothed (Gaussian, 2 px) and its
    local maxima above `thr`, with at least `own_min` on the own colour and at least `min_sep` px
    apart, are the centres; each is refined to the mean position of the raw-score pixels within
    3 px of it that score at least the peak minus 0.02."""
    if dilate:
        own_d = ndimage.binary_dilation(own, iterations=dilate)
        occ_d = ndimage.binary_dilation(occluder, iterations=dilate)
    else:
        own_d, occ_d = own, occluder
    k = ring_kernel(R, half_width)
    s_own = signal.fftconvolve(own_d.astype(float), k, mode="same")
    s_occ = signal.fftconvolve((occ_d & ~own_d).astype(float), k, mode="same")
    score = s_own + s_occ
    sm = ndimage.gaussian_filter(score, 2.0)
    near_max = ndimage.maximum_filter(score, size=5)
    near_own = ndimage.maximum_filter(s_own, size=5)
    peak = (sm == ndimage.maximum_filter(sm, size=2 * int(min_sep) + 1)) & (near_max >= thr) & (near_own >= own_min)
    if box is not None:
        c0, r0, c1, r1 = box
        m = np.zeros_like(peak)
        m[r0:r1, c0:c1] = True
        peak &= m
    out = []
    H, W = score.shape
    for r, c in np.argwhere(peak):
        rs, re, cs, ce = max(0, r - 3), min(H, r + 4), max(0, c - 3), min(W, c + 4)
        sub = score[rs:re, cs:ce]
        yy, xx = np.mgrid[rs:re, cs:ce]
        sel = sub >= sub.max() - 0.02
        out.append({"row": float(yy[sel].mean()), "col": float(xx[sel].mean()), "score": float(near_max[r, c]),
                    "own": float(near_own[r, c])})
    return out


def thick_only(mask, min_thick):
    """The parts of a mask at least `min_thick` px across (thin strokes removed by an opening)."""
    r = max(1, int(min_thick // 2))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return ndimage.binary_opening(mask, structure=(yy ** 2 + xx ** 2) <= r * r)


# --------------------------------------------------------------------------- thick lines

def thick_line_rows(mask, col, min_thick, halfwin=1):
    """Centre rows of the runs of a thick line in column `col` after removing strokes thinner than
    `min_thick` (opening with a disk). Returns [(centre, half_height)]."""
    r = max(1, int(min_thick // 2))
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = (yy ** 2 + xx ** 2) <= r * r
    c0, c1 = max(0, col - 3 * r), min(mask.shape[1], col + 3 * r + 1)
    sub = ndimage.binary_opening(mask[:, c0:c1], structure=disk)
    v = sub[:, col - c0 - halfwin: col - c0 + halfwin + 1].any(axis=1)
    return [((s + e - 1) / 2.0, (e - s) / 2.0) for s, e in runs(v)]


# --------------------------------------------------------------------------- vertical stems

def vertical_extent(mask, col, row, band=1, gap=2):
    """From `row`, walk up and down the vertical line through column `col` (± band) in the mask,
    bridging gaps of at most `gap` px. Returns (top, bottom) rows."""
    H = mask.shape[0]
    c0, c1 = max(0, int(round(col)) - band), int(round(col)) + band + 1
    on = mask[:, c0:c1].any(axis=1)

    def walk(step):
        r, last, miss = int(round(row)), int(round(row)), 0
        while 0 <= r + step < H:
            r += step
            if on[r]:
                last, miss = r, 0
            else:
                miss += 1
                if miss > gap:
                    break
        return last

    return walk(-1), walk(1)
