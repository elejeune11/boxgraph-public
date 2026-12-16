"""Fig. 4 (p. 4): critical temperature vs spring stiffness; reads one of the four curves.

The curves never cross: at any k_s they stack bottom-to-top as lambda = 50, 100, 150, 200.
Curves that leave the top of the box (Delta t_c > 1000) are simply absent at that column,
so a curve is identified by its rank counted from the bottom.
"""
import numpy as np
from scipy import ndimage

CURVE = 2  # rank from the bottom: 0 = lambda 50, 1 = 100, 2 = 150, 3 = 200


def _runs(mask):
    idx = np.flatnonzero(mask)
    if idx.size == 0:
        return []
    cuts = np.flatnonzero(np.diff(idx) > 1)
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return list(zip(starts, ends))


def _frame(d):
    H, W = d.shape
    cols = np.flatnonzero(d.sum(axis=0) > 0.6 * H)
    rows = np.flatnonzero(d.sum(axis=1) > 0.6 * W)
    return cols.min(), cols.max(), rows.min(), rows.max()  # left, right, top, bottom lines


def _centres(line):
    return np.array([(a + b) / 2 for a, b in _runs(line)])


def _calibrate(d):
    xl, xr, yt, yb = _frame(d)
    # major y ticks stick out ~70 px left of the axis, minor ones ~33 px: sample 55 px out
    yt_rows = _centres(d[:, xl - 55])
    yt_rows = yt_rows[(yt_rows > yt - 20) & (yt_rows < yb + 20)]
    ylab = np.linspace(1000, 0, len(yt_rows))  # labels 1000 (top) ... 0 (bottom), step 100
    assert len(yt_rows) == 11, len(yt_rows)
    ay, by = np.polyfit(yt_rows, ylab, 1)
    ymis = np.max(np.abs(ay * yt_rows + by - ylab))
    # major x ticks (decades 10 ... 100000) reach ~70 px below the axis, minor ones ~35: sample 50 px below
    xt_cols = _centres(d[yb + 50, :])
    xt_cols = xt_cols[(xt_cols > xl - 20) & (xt_cols < xr + 20)]
    assert len(xt_cols) == 5, len(xt_cols)
    xlab = np.arange(1, 6, dtype=float)  # log10 of 10 ... 100000
    ax, bx = np.polyfit(xlab, xt_cols, 1)
    xmis = np.max(np.abs(ax * xlab + bx - xt_cols))
    return (xl, xr, yt, yb), (ax, bx, xmis), (ay, by, ymis)


def read(image, at):
    d = image.mean(axis=2) < 128
    (xl, xr, yt, yb), (ax, bx, xmis), (ay, by, ymis) = _calibrate(d)
    inner = np.zeros_like(d)
    inner[yt + 4:yb - 3, xl + 4:xr - 3] = d[yt + 4:yb - 3, xl + 4:xr - 3]
    # drop the "lambda = ..." labels: small separate components; curves span hundreds of pixels
    lab, n = ndimage.label(inner, structure=np.ones((3, 3)))
    keep = np.zeros(n + 1, bool)
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) > 250:
            keep[i] = True
    curves = keep[lab]
    out = []
    for x in at:
        col = int(round(ax * np.log10(x) + bx))
        runs = _runs(curves[:, col])
        runs = sorted(runs, key=lambda r: -r[0])  # bottom first
        if len(runs) > 4:
            out.append({"x": x, "y": None, "note": "more runs than curves: a label touches a curve here"})
            continue
        if CURVE >= len(runs):
            out.append({"x": x, "y": None, "note": "curve above the top of the plot box (or merged) here"})
            continue
        a, b = runs[CURVE]
        row = (a + b) / 2
        half = (b - a) / 2 + 2.0 + ymis / abs(ay)
        y = ay * row + by
        lo, hi = sorted([ay * (row + half) + by, ay * (row - half) + by])
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [col, float(row)], "px_lo": float(row - half), "px_hi": float(row + half),
                    "note": f"{len(runs)} curves in this column; run {a}-{b}; calib misfit x {xmis:.1f}px y {ymis:.1f}px"})
    return out
