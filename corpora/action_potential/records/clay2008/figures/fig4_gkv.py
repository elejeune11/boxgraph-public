"""Fig. 4: the circles (normalized end-of-step K+ currents, the gK-V relation), read by marker.

Calibration from the image: the abscissa is the longest dark row, the V = 0 axis the longest dark
column; x ticks are the short marks standing on the abscissa (labels -40, 40 printed; the marks fall
every 20 mV with 0 at the vertical axis); y ticks are the short marks right of the vertical axis
(labels 0.5 and 1.0), with 0 on the abscissa. Circles are what survives a morphological opening
that removes the 1-px curves, axes and text; touching circles are split by k-means with the count
set by the blob's area over the median single-circle area.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.cluster.vq import kmeans2


def _disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r + 0.5


def _fit(px, val):
    a, b = np.polyfit(px, val, 1)
    mis = float(np.max(np.abs(np.polyval([a, b], px) - val))) if len(px) > 2 else 0.0
    return a, b, mis


def read(image, at):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 140
    H, W = dark.shape
    axis_row = int(np.argmax(dark.sum(axis=1)))
    axis_col = int(np.argmax(dark.sum(axis=0)))
    # x ticks: 1-2 px wide marks standing 4+ px on the abscissa
    cands = [c for c in range(2, W - 2)
             if dark[axis_row - 4:axis_row, c].all() and not dark[axis_row - 4:axis_row, c - 2].any()
             and not dark[axis_row - 4:axis_row, c + 2].any()]
    # merge adjacent columns
    ticks = []
    for c in cands:
        if ticks and c - ticks[-1][-1] <= 1:
            ticks[-1].append(c)
        else:
            ticks.append([c])
    tcols = np.array([np.mean(t) for t in ticks])
    right = tcols.max()
    s = (right - axis_col) / 40.0  # px per mV from the 0 (vertical axis) and the "40" label at the right end
    labels = np.round((tcols - axis_col) / s / 20.0) * 20.0
    ax, bx, misx = _fit(tcols, labels)
    # y ticks: marks starting at the vertical axis and running right 6+ px
    yrows = [r for r in range(H) if r != axis_row and dark[r, axis_col + 1:axis_col + 7].all()]
    yrows = sorted(set(yrows))
    yr = [axis_row] + sorted(yrows, reverse=True)
    yv = [0.0, 0.5, 1.0][:len(yr)]
    ay, by, misy = _fit(np.array(yr, float), np.array(yv))
    # circles
    op = ndi.binary_opening(dark, structure=_disk(2))
    lab, n = ndi.label(op)
    blobs = ndi.find_objects(lab)
    areas = np.array([(lab[sl] == i + 1).sum() for i, sl in enumerate(blobs)])
    single = float(np.median(areas))
    out = []
    for i, sl in enumerate(blobs):
        rr, cc = np.nonzero(lab == i + 1)
        k = max(1, int(round(areas[i] / single)))
        if k == 1:
            cents = [(rr.mean(), cc.mean())]
            pxerr = 1.0
        else:
            pts = np.column_stack([rr, cc]).astype(float)
            # initialise along the blob's long axis, deterministic
            order = np.argsort(cc + 0.0 * rr)
            init = np.array([pts[order[int((j + 0.5) * len(order) / k)]] for j in range(k)])
            cent, _ = kmeans2(pts, init, minit="matrix", iter=50)
            cents = [tuple(c) for c in cent]
            pxerr = 2.0
        for r, c in cents:
            out.append((float(c), float(r), pxerr, k))
    out.sort()
    xs = np.array([ax * c + bx for c, r, e, k in out])
    ys = np.array([ay * r + by for c, r, e, k in out])
    res = []
    for j, (c, r, e, k) in enumerate(out):
        # local slope from neighbours, to carry the x uncertainty into y
        lo_j, hi_j = max(0, j - 1), min(len(out) - 1, j + 1)
        slope = abs((ys[hi_j] - ys[lo_j]) / (xs[hi_j] - xs[lo_j])) if xs[hi_j] != xs[lo_j] else 0.0
        dy = e * abs(ay) + misy + slope * (e * abs(ax) + misx)
        res.append({"x": round(float(xs[j]), 2), "y": float(ys[j]), "lo": float(ys[j] - dy), "hi": float(ys[j] + dy),
                    "px": [c, r], "note": "circle" if k == 1 else f"one of {k} touching circles, split by k-means"})
    return res
