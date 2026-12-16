"""Fig. 3: the circles (instantaneous K+ current after the second step), read by marker.

Calibration from the image: the abscissa is the longest dark row and the V = 0 axis the longest dark
column. x ticks are the short marks standing on the abscissa; the printed labels -100 and -50 show
they fall every 25 mV, with 0 at the vertical axis. y ticks are the short marks right of the vertical
axis, labelled 2, 4, 6 (mA cm^-2) upward from 0 on the abscissa. Circles are what survives a
morphological opening that removes the 1-px curves, axes and text.
"""
import numpy as np
from scipy import ndimage as ndi


def _disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r + 0.5


def _group(idx):
    groups = []
    for c in idx:
        if groups and c - groups[-1][-1] <= 1:
            groups[-1].append(c)
        else:
            groups.append([c])
    return np.array([np.mean(g) for g in groups])


def _fit(px, val):
    a, b = np.polyfit(px, val, 1)
    mis = float(np.max(np.abs(np.polyval([a, b], px) - val)))
    return a, b, mis


def read(image, at):
    gray = image.astype(float).mean(axis=2)
    dark = gray < 140
    H, W = dark.shape
    axis_row = int(np.argmax(dark.sum(axis=1)))
    axis_col = int(np.argmax(dark.sum(axis=0)))
    # x ticks: thin marks standing 4+ px on the abscissa, clear 2 px either side
    xc = [c for c in range(3, W - 3)
          if dark[axis_row - 4:axis_row, c].all() and not dark[axis_row - 4:axis_row, c - 2].any()
          and not dark[axis_row - 4:axis_row, c + 2].any()]
    xc = [c for c in _group(xc) if abs(c - axis_col) > 2]
    tx = np.array(sorted(xc + [float(axis_col)]))
    s = float(np.median(np.diff(tx)))
    xl = np.round((tx - axis_col) / s) * 25.0
    ax, bx, misx = _fit(tx, xl)
    # y ticks: marks running 5+ px right from the vertical axis
    yr = [r for r in range(H) if r != axis_row and dark[r, axis_col + 1:axis_col + 6].all()]
    ty = np.array(sorted(_group(yr).tolist() + [float(axis_row)]))
    sy = float(np.median(np.diff(ty)))
    yl = np.round((axis_row - ty) / sy) * 2.0
    ay, by, misy = _fit(ty, yl)
    op = ndi.binary_opening(dark, structure=_disk(2))
    lab, n = ndi.label(op)
    res = []
    for i in range(1, n + 1):
        rr, cc = np.nonzero(lab == i)
        c, r = float(cc.mean()), float(rr.mean())
        x = ax * c + bx
        y = ay * r + by
        dy = 1.0 * abs(ay) + misy
        res.append({"x": round(float(x), 2), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "px": [c, r], "note": "circle; the interval is 1 px of centring plus the y calibration misfit"})
    res.sort(key=lambda d: d["x"])
    return res
