"""Shared helpers for the Fry 2013 figure readings (vector figures, rendered at high dpi).

Calibration: the plot frame is found as the longest dark rows and columns; tick marks are the
short dark runs just outside the left and bottom frame lines; the evenly spaced tick positions
are matched in order to the printed tick labels that the reading passes in, and a straight line
is fitted (pixel -> value). The misfit of that fit is kept and enters every interval.
"""

import numpy as np


def dark(image, level=128):
    return image.astype(float).mean(axis=2) < level


def _runs(v):
    """Centres of runs of True in a 1-D boolean array."""
    idx = np.nonzero(v)[0]
    if len(idx) == 0:
        return []
    out, s, p = [], idx[0], idx[0]
    for i in idx[1:]:
        if i != p + 1:
            out.append(((s + p) / 2.0, p - s + 1))
            s = i
        p = i
    out.append(((s + p) / 2.0, p - s + 1))
    return out


def _bands(lines):
    """Group consecutive indices into bands, return their centres."""
    if not lines:
        return []
    out, cur = [], [lines[0]]
    for v in lines[1:]:
        if v == cur[-1] + 1:
            cur.append(v)
        else:
            out.append(cur)
            cur = [v]
    out.append(cur)
    return [(float(np.mean(b)), len(b)) for b in out]


def frame(d, frac=0.3):
    """Rows and columns of the long frame lines: (left, right, top, bottom, line width)."""
    H, W = d.shape

    def longest(v):
        rs = _runs(v)
        return max((n for _, n in rs), default=0)

    # a frame line is one unbroken run (a column of text letters is not)
    rows = _bands([r for r in range(H) if longest(d[r]) > frac * W])
    cols = _bands([c for c in range(W) if longest(d[:, c]) > frac * H])
    top, bottom = rows[0], rows[-1]
    left, right = cols[0], cols[-1]
    width = float(np.mean([top[1], bottom[1], left[1], right[1]]))
    return left[0], right[0], top[0], bottom[0], width


def ticks_below(d, bottom, width, lo, hi, depth=10):
    """Columns of the tick marks hanging below the bottom frame line, between columns lo and hi."""
    r = int(round(bottom + width / 2 + depth))
    return [c for c, n in _runs(d[r]) if lo - 3 <= c <= hi + 3 and n <= 3 * width]


def ticks_left(d, left, width, lo, hi, depth=10):
    """Rows of the tick marks sticking out left of the left frame line, between rows lo and hi."""
    c = int(round(left - width / 2 - depth))
    return [r for r, n in _runs(d[:, c]) if lo - 3 <= r <= hi + 3 and n <= 3 * width]


def fit_axis(px, values):
    """Least-squares line value = a + b * px; returns (a, b, misfit in pixels)."""
    px = np.asarray(px, float)
    values = np.asarray(values, float)
    if len(px) != len(values):
        raise ValueError(f"found {len(px)} ticks for {len(values)} labels: {list(px)}")
    b, a = np.polyfit(px, values, 1)
    resid_px = (values - (a + b * px)) / b
    return a, b, max(float(np.abs(resid_px).max()), 0.5)


def calibrate(image, xlabels, ylabels, depth=10):
    """Frame and tick calibration. Returns dict with x and y fits and the frame."""
    d = dark(image)
    left, right, top, bottom, width = frame(d)
    xt = ticks_below(d, bottom, width, left, right, depth)
    yt = ticks_left(d, left, width, top, bottom, depth)
    xa, xb, xm = fit_axis(xt, xlabels)
    ya, yb, ym = fit_axis(sorted(yt, reverse=True), ylabels)
    return {"d": d, "left": left, "right": right, "top": top, "bottom": bottom, "width": width,
            "xa": xa, "xb": xb, "xmis": xm, "ya": ya, "yb": yb, "ymis": ym,
            "xticks": xt, "yticks": yt}


def col_of(cal, x):
    return (x - cal["xa"]) / cal["xb"]


def val_y(cal, row):
    return cal["ya"] + cal["yb"] * row


def row_of(cal, y):
    return (y - cal["ya"]) / cal["yb"]
