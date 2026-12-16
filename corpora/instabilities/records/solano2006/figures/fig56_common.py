"""Figs. 5a-d (p. 6) and 6a-d (p. 7): post-buckled load, maximum deflection, angle and curvature
against Delta t. Shared by the fig5*/fig6* reading files.

Everything is found in the image:
- the plot box (the four frame lines: columns / rows dark over most of the crop);
- the major ticks of each axis: the row (or column) just outside the axis line where the number
  of tick marks equals the number of printed labels and they are evenly spaced (the minor ticks
  are shorter and give twice as many marks nearer the axis); they are matched to the printed
  labels and fitted by a straight line (the misfit is reported);
- the curves: dark pixels inside the box, with the legend (a framed box) blanked and the thick
  strokes of the "lambda = ..." and "k_s" labels removed (pixels that survive an erosion that the
  thin curve lines do not survive, grown back by a few pixels).

A curve is identified at each x position by the number of curves crossing that column and its
rank counted from the top of the box, as seen in the image (given per position in the reading
file). The gaps of the dashed curves are closed first (see closed). A column where the stated
count is not found is not read.
"""
import numpy as np
from scipy import ndimage

GAP = 20


def _runs(mask):
    idx = np.flatnonzero(mask)
    if idx.size == 0:
        return []
    cuts = np.flatnonzero(np.diff(idx) > 1)
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return list(zip(starts.tolist(), ends.tolist()))


def _longest(line):
    return max((b - a + 1 for a, b in _runs(line)), default=0)


def frame(d):
    H, W = d.shape
    vlen = np.array([_longest(d[:, c]) for c in range(W)])
    cols = np.flatnonzero(vlen > 0.55 * H)
    hlen = np.array([_longest(d[r, :]) for r in range(H)])
    rows = np.flatnonzero(hlen > 0.55 * W)
    # outermost groups of lines: left and right frame, top and bottom frame
    return int(cols.min()), int(cols.max()), int(rows.min()), int(rows.max())


def _ticks(lines, n, lo, hi):
    """lines: iterable of 1-d masks at increasing distance from the axis. Return the centres of the
    first set of exactly n evenly spaced marks within [lo, hi]."""
    found = []
    for line in lines:
        c = np.array([(a + b) / 2 for a, b in _runs(line)])
        c = c[(c > lo) & (c < hi)]
        if len(c) == n:
            k = np.arange(n)
            a, b = np.polyfit(k, c, 1)
            if np.max(np.abs(a * k + b - c)) < 3:
                found.append(c)
    assert found, "no regular set of major ticks"
    return found[len(found) // 2]


def _fit(px, val):
    a, b = np.polyfit(px, val, 1)          # value = a * px + b
    mis = float(np.max(np.abs(a * px + b - val)) / abs(a))   # in pixels
    return float(a), float(b), mis


def calibrate(d, ylabels, xlabels, side="left"):
    xl, xr, yt, yb = frame(d)
    if side == "left":
        lines = [d[:, xl - o] for o in range(8, 110)]
    else:
        lines = [d[:, xr + o] for o in range(8, 110)]
    yrows = np.sort(_ticks(lines, len(ylabels), yt - 25, yb + 25))
    yfit = _fit(yrows, np.array(ylabels[::-1], float))   # labels listed bottom to top
    xcols = np.sort(_ticks([d[yb + o, :] for o in range(8, 110)], len(xlabels), xl - 25, xr + 25))
    xfit = _fit(np.array(xlabels, float), xcols)          # column = a * x + b
    xfit = (xfit[0], xfit[1], float(np.max(np.abs(xfit[0] * np.array(xlabels, float) + xfit[1] - xcols))))
    return (xl, xr, yt, yb), xfit, yfit


def curves(d, box, erode=5):
    xl, xr, yt, yb = box
    inner = np.zeros_like(d)
    inner[yt + 6:yb - 5, xl + 6:xr - 5] = d[yt + 6:yb - 5, xl + 6:xr - 5]
    # legend: a component whose bounding box has a dark top edge over most of its width
    lab, n = ndimage.label(inner, structure=np.ones((3, 3)))
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if w > 300 and h > 150:
            comp = lab[sl] == i
            top = comp[:6, :].any(axis=0).mean()
            bot = comp[-6:, :].any(axis=0).mean()
            if top > 0.7 and bot > 0.7:
                inner[max(sl[0].start - 8, 0):sl[0].stop + 8, max(sl[1].start - 8, 0):sl[1].stop + 8] = False
    # label text: strokes thicker than the curve lines
    # (not used where the curves themselves are drawn with thick lines: erode=0)
    if not erode:
        return inner
    thick = ndimage.binary_erosion(inner, structure=np.ones((erode, erode)))
    thick = ndimage.binary_dilation(thick, structure=np.ones((3, 3)), iterations=6)
    return inner & ~thick


def _disk(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return xx * xx + yy * yy <= r * r


def closed(c):
    """Bridge the gaps of the dashed lines (dashes about 35 px, gaps about 30 px at 900 dpi): each
    short straight component (a dash) is extended by GAP px beyond both ends along its own
    direction (its principal axis), so that each curve crosses a column as one run. The added
    pixels lie on the dash's line, so the centre of a run stays on the curve."""
    out = c.copy()
    lab, n = ndimage.label(c, structure=np.ones((3, 3)))
    H, W = c.shape
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) > 80:
            continue
        rr, cc = np.nonzero(lab[sl] == i)
        if rr.size < 5:
            continue
        pts = np.c_[rr + sl[0].start, cc + sl[1].start].astype(float)
        m = pts.mean(axis=0)
        _, _, vt = np.linalg.svd(pts - m, full_matrices=False)
        u = vt[0]
        proj = (pts - m) @ u
        for end, sgn in ((proj.max(), 1.0), (proj.min(), -1.0)):
            for t in np.arange(0.0, GAP + 0.5, 0.5):
                r, q = m + u * (end + sgn * t)
                r, q = int(round(r)), int(round(q))
                if 0 <= r < H and 0 <= q < W:
                    out[r, q] = True
    return out


def read_ranked(image, at, spec, ylabels, xlabels, side="left", erode=5):
    """spec: {x value: (n curves crossing that column, rank from the top, 0-based)}.

    The row at x is the centre of the ranked run in the column (after closing the dash gaps). The
    interval is the half height of the run (the line thickness, stretched where the line is steep),
    the y calibration misfit, 1.5 px for placing the line, and the x calibration misfit (plus half
    a pixel) times the curve's rise per column."""
    d = image.mean(axis=2) < 200
    box, (ax, bx, xmis), (ay, by, ymis) = calibrate(d, ylabels, xlabels, side)
    c = closed(curves(d, box, erode))
    out = []
    for x in at:
        if x not in spec:
            out.append({"x": x, "y": None, "note": "no curve identification for this position"})
            continue
        n, k = spec[x]
        col = int(round(ax * x + bx))
        runs = _runs(c[:, col])
        if len(runs) != n:
            out.append({"x": x, "y": None, "note": f"{len(runs)} curves cross this column, not {n} (curves merge or a label touches)"})
            continue
        a, b = runs[k]
        row = (a + b) / 2
        # the run's height is about the curve's rise over one column: an error of xmis + 0.5 px in
        # the column moves the row by that much again
        half = (b - a) / 2 + 1.5 + ymis + max(b - a - 1, 1) * (xmis + 0.5)
        y = ay * row + by
        lo, hi = sorted([ay * (row + half) + by, ay * (row - half) + by])
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [col, float(row)], "px_lo": float(row - half), "px_hi": float(row + half),
                    "note": f"curve {k + 1} of {n} from the top; rows {a}-{b}; calib misfit x {xmis:.1f}px y {ymis:.1f}px"})
    return out


def runs_at(image, xs, ylabels, xlabels, side="left", erode=5):
    """Development aid: the curve rows (as values) crossing the columns at xs."""
    d = image.mean(axis=2) < 200
    box, (ax, bx, xmis), (ay, by, ymis) = calibrate(d, ylabels, xlabels, side)
    c = closed(curves(d, box, erode))
    res = {}
    for x in xs:
        col = int(round(ax * x + bx))
        res[x] = [round(ay * (a + b) / 2 + by, 4) for a, b in _runs(c[:, col])]
    return box, (ax, bx, xmis), (ay, by, ymis), res
