"""Shared calibration code for the novikova2017 figure readings.

The panels are raster images (Mathematica frames) embedded in the PDF. Calibration, all from the
image:
  frame   the plot frame is the set of rows and columns whose longest dark run is at least 60% of
          the longest such run; each side is the band of those rows/columns, and its centre line is
          the band's middle.
  ticks   tick marks stand inward from a frame side: per column (row), the run of dark pixels
          continuing from the inner edge of the frame band. Runs of lo..hi pixels, at most 14 px
          wide, are candidate ticks; the largest evenly spaced subset (boxgraph.digitize
          .regular_ticks) is kept and matched in order to the printed labels that lie strictly
          inside the frame. The frame's centre lines are matched to the labels printed at the
          corners when the caller says so (Mathematica frames start and end at the plot range).
  fit     value = a + b * pixel (or log10 value for a log axis) by least squares; the misfit is the
          largest distance in pixels between a mark and the fitted line.
"""

import numpy as np

from boxgraph.digitize import regular_ticks


def gray(image):
    return image[..., :3].astype(float).mean(axis=2)


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    r = _runs(v)
    return max((b - a for a, b in r), default=0)


def frame(dark, frac=0.6, region=None):
    """Frame band edges. region = (r0, r1, c0, c1) restricts the search (for an inset)."""
    r0, r1, c0, c1 = region if region else (0, dark.shape[0], 0, dark.shape[1])
    sub = dark[r0:r1, c0:c1]
    rl = np.array([_longest(sub[i]) for i in range(sub.shape[0])])
    cl = np.array([_longest(sub[:, j]) for j in range(sub.shape[1])])
    rows = np.flatnonzero(rl >= frac * rl.max())
    cols = np.flatnonzero(cl >= frac * cl.max())

    def band(idx, first):
        idx = sorted(idx)
        grp = [idx[0]] if first else [idx[-1]]
        seq = idx if first else idx[::-1]
        for k in seq[1:]:
            if abs(k - grp[-1]) == 1:
                grp.append(k)
            else:
                break
        return min(grp), max(grp)

    t, b, lft, rgt = band(rows, True), band(rows, False), band(cols, True), band(cols, False)
    return {"top": (t[0] + r0, t[1] + r0), "bottom": (b[0] + r0, b[1] + r0),
            "left": (lft[0] + c0, lft[1] + c0), "right": (rgt[0] + c0, rgt[1] + c0)}


def _centre(band):
    return (band[0] + band[1]) / 2.0


def _tick_cands(lengths, offset, lo, hi):
    """Runs standing at least lo and at most hi pixels further inward than the frame's usual inner
    edge (the median run along that side: the anti-aliased edge of the frame line)."""
    base = float(np.median(lengths)) if len(lengths) else 0.0
    out, cur = [], []
    for i, n in enumerate(list(lengths) + [base]):
        if lo <= n - base <= hi:
            cur.append(i)
        elif cur:
            if len(cur) <= 14:
                out.append(offset + (cur[0] + cur[-1]) / 2.0)
            cur = []
    return out


def _inward(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def ticks(dark, fr, side, lo=3, hi=40):
    t, b, lf, rt = fr["top"], fr["bottom"], fr["left"], fr["right"]
    if side == "bottom":
        L = [_inward(dark[t[1] + 1:b[0], c][::-1]) for c in range(lf[1] + 1, rt[0])]
        return _tick_cands(L, lf[1] + 1, lo, hi)
    if side == "left":
        L = [_inward(dark[r, lf[1] + 1:rt[0]]) for r in range(t[1] + 1, b[0])]
        return _tick_cands(L, t[1] + 1, lo, hi)
    raise ValueError(side)


def fit(pix, vals, log=False, what="axis"):
    if len(pix) != len(vals):
        raise ValueError(f"{what}: {len(pix)} marks at {pix} for {len(vals)} labels {vals}")
    p = np.array(pix, float)
    v = np.log10(np.array(vals, float)) if log else np.array(vals, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return {"a": float(a), "b": float(b), "misfit": mis, "log": log}


def to_value(ax, px):
    v = ax["a"] + ax["b"] * px
    return float(10 ** v) if ax["log"] else float(v)


def to_pixel(ax, val):
    v = np.log10(val) if ax["log"] else val
    return float((v - ax["a"]) / ax["b"])


def calibrate(dark, fr, xlabels, ylabels, x_corners=None, y_corners=None, xlog=False, ylog=False,
              tick_lo=3, tick_hi=40):
    """x_corners = (value at the left frame line, value at the right frame line) or None;
    y_corners = (value at the bottom frame line, value at the top frame line) or None.
    xlabels/ylabels are the labels whose tick marks stand strictly inside the frame."""
    # the raster is a 300 dpi image replicated in 4 x 4 blocks at 1200 dpi: tick centres are
    # quantised to 4 px, so the even-spacing test allows 8 px
    # candidates within 12 px of the perpendicular frame lines are the frame's own corners
    xc = [c for c in ticks(dark, fr, "bottom", tick_lo, tick_hi)
          if fr["left"][1] + 12 < c < fr["right"][0] - 12]
    yc = [r for r in ticks(dark, fr, "left", tick_lo, tick_hi)
          if fr["top"][1] + 12 < r < fr["bottom"][0] - 12]
    xt = regular_ticks(xc, tol=8.0, min_gap=40.0)
    yt = regular_ticks(yc, tol=8.0, min_gap=40.0)
    xp, xv = sorted(xt), sorted(xlabels)
    yp, yv = sorted(yt, reverse=True), sorted(ylabels)
    # a corner is used only where the paper prints a label at that frame line
    lo_x, hi_x = x_corners if x_corners else (None, None)
    lo_y, hi_y = y_corners if y_corners else (None, None)
    if lo_x is not None:
        xp, xv = [_centre(fr["left"])] + xp, [lo_x] + xv
    if hi_x is not None:
        xp, xv = xp + [_centre(fr["right"])], xv + [hi_x]
    if lo_y is not None:
        yp, yv = [_centre(fr["bottom"])] + yp, [lo_y] + yv
    if hi_y is not None:
        yp, yv = yp + [_centre(fr["top"])], yv + [hi_y]
    return fit(xp, xv, xlog, "x axis"), fit(yp, yv, ylog, "y axis"), xt, yt
