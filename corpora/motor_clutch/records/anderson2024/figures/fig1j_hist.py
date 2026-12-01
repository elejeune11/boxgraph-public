"""Fig. 1J (PDF p. 6): histogram of vascular deformation speeds; the height of each stacked bar
(U251 red + PDX blue) is the number of observations in that bin. Negative speed = pulling.

Calibration: the y axis is the longest dark vertical line; its major ticks (left of it, crossing a
band) are matched to the labels 0, 2, 4, 6. The x axis is the longest dark row; the tick marks below
it are evenly spaced at 1 nm/sec; the leftmost (the y axis itself, which reaches below the baseline)
is matched to -8 and the others in order to -7 ... 6 (the labels -5, 0, 5 sit under the 4th, 9th
and 14th of them, which the code checks by requiring 15 ticks evenly spaced).
Bars: red or blue saturated pixels; at each tick column the top of the stack is the first coloured
row from the top within +-25% of the tick spacing. No coloured pixel there -> count 0.
Interval: +-3 px for the bar edge plus the calibration misfit.
"""
import numpy as np


def _clusters(idx, min_gap=3):
    idx = np.asarray(sorted(idx))
    if idx.size == 0:
        return []
    out, start, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - prev > min_gap:
            out.append((start, prev))
            start = i
        prev = i
    out.append((start, prev))
    return out


def read(image, at):
    img = image.astype(float)
    mx, mn = img.max(2), img.min(2)
    dark = (mx < 100) & (mx - mn < 40)
    H, W = dark.shape
    colsum = dark.sum(0)
    yc = max(_clusters(np.where(colsum >= 0.6 * colsum.max())[0]), key=lambda c: colsum[c[0]:c[1] + 1].max())
    rowsum = dark.sum(1)
    xr = max(_clusters(np.where(rowsum >= 0.6 * rowsum.max())[0]), key=lambda r: rowsum[r[0]:r[1] + 1].max())
    band = 40
    sub = dark[:xr[1], max(0, yc[0] - band): yc[0] - 3]
    yt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(1) >= 0.75 * sub.shape[1])[0]) if b - a < 40]
    ylab = [6, 4, 2, 0]
    if len(yt) != 4:
        raise ValueError(f"y ticks {yt}")
    fy = np.polyfit(yt, ylab, 1)
    ry = float(np.abs(np.polyval(fy, yt) - ylab).max())
    sub = dark[xr[1] + 3: xr[1] + 3 + band, :]
    xt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(0) >= 0.75 * band)[0]) if b - a < 40]
    if len(xt) != 15:
        raise ValueError(f"x ticks {len(xt)}: {xt}")
    sp = np.diff(xt)
    if sp.max() - sp.min() > 0.08 * sp.mean():
        raise ValueError(f"x ticks not evenly spaced: {sp}")
    xlab = list(range(-8, 7))
    col = ((img[..., 0] > 180) & (img[..., 1] < 90) & (img[..., 2] < 90)) | \
          ((img[..., 2] > 180) & (img[..., 0] < 90) & (img[..., 1] < 90))
    half = int(0.25 * sp.mean())
    out = []
    for x, c in zip(xlab, xt):
        cols = np.arange(int(c) - half, int(c) + half + 1)
        rows = np.where(col[: xr[0], cols].mean(1) > 0.5)[0]
        e = 3 * abs(fy[0]) + ry
        if rows.size == 0:
            out.append({"x": float(x), "y": 0.0, "lo": 0.0, "hi": e, "px": [float(c), float(xr[0])],
                        "note": "no bar at this bin: count 0"})
            continue
        top = int(rows.min())
        y = float(np.polyval(fy, top))
        out.append({"x": float(x), "y": y, "lo": y - e, "hi": y + e, "px": [float(c), float(top)],
                    "note": f"stack top at row {top}"})
    return out
