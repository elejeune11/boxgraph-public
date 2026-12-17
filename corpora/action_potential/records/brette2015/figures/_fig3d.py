"""Shared calibration for Fig. 3 D right (PDF p. 6): vector strength r against input frequency,
both on log axes. Navy filled squares with error bars joined by a navy line (sine + noise
injection, n = 14) and a grey band (noise injection, n = 18, a thick line with a hatched band).

The panel is a bitmap embedded at low resolution: rendered at 1200 dpi it is made of blocks of
8 x 8 px. Every position is uncertain by at least half a block.

Calibration, from the image:
- the plot box: the two column bands whose longest dark-grey run is over 40% of the crop height
  (left and right edges) and the two row bands whose longest run is over 50% of the width;
- y ticks point left from the left edge: rows where the ink continues 5-120 px left of it. The
  two longest (more than 1.5 x the median length) are the labelled ticks 1 and 0.1. A provisional
  log line through them assigns every other tick the nearest value k x 10^d (k = 1..9) of a log
  axis; log10(value) is then fitted on all ticks by a straight line in the row;
- x ticks point down from the bottom edge, treated the same way with the labelled ticks 10 and
  100;
- the misfit is the largest distance (px) of a tick from its fitted position.
"""

import numpy as np

BLOCK = 8.0


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _longest(v):
    return max([e - s for s, e in _runs(v)] or [0])


def _log_fit(ticks, labels):
    """ticks: (centre px, length). The two long ticks carry labels[0], labels[1]."""
    lengths = np.array([n for _, n in ticks], float)
    longs = [p for p, n in ticks if n > 1.5 * np.median(lengths)]
    if len(longs) != 2:
        raise RuntimeError(f"expected two long ticks, found {longs}")
    p = np.array(sorted(longs))
    lv = np.log10(labels)
    b0 = (lv[1] - lv[0]) / (p[1] - p[0])
    a0 = lv[0] - b0 * p[0]
    px, val = [], []
    for c, _ in ticks:
        lg = a0 + b0 * c
        d = np.floor(lg)
        k = np.clip(np.round(10 ** (lg - d)), 1, 10)
        px.append(c)
        val.append(np.log10(k) + d)
    b, a = np.polyfit(px, val, 1)
    mis = float(np.max(np.abs(np.array(val) - (a + b * np.array(px))) / abs(b)))
    return a, b, mis, list(zip(px, [10 ** v for v in val]))


def calibrate(image):
    rgb = image[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    ink = (rgb.mean(axis=2) < 90) & (np.abs(r - b) < 40)
    H, W = ink.shape
    colrun = np.array([_longest(ink[:, c]) for c in range(W)])
    cols = np.flatnonzero(colrun > 0.4 * H)
    left = int(cols.min())
    right_edge = int(cols.max())
    rowrun = np.array([_longest(ink[k]) for k in range(H)])
    rows = np.flatnonzero(rowrun > 0.5 * W)
    top = int(rows.min())
    bottom = int(rows.max())
    lrun = np.zeros(H, int)
    for k in range(H):
        n = 0
        while left - 1 - n >= 0 and ink[k, left - 1 - n]:
            n += 1
        lrun[k] = n
    yt = [((s + e - 1) / 2.0, int(lrun[s:e].max())) for s, e in _runs((lrun > 5) & (lrun < 120))]
    drun = np.zeros(W, int)
    for c in range(W):
        n = 0
        while bottom + 1 + n < H and ink[bottom + 1 + n, c]:
            n += 1
        drun[c] = n
    xt = [((s + e - 1) / 2.0, int(drun[s:e].max())) for s, e in _runs((drun > 5) & (drun < 120))]
    ay, by, my, ymarks = _log_fit(yt, [1.0, 0.1])
    ax, bx, mx, xmarks = _log_fit(xt, [10.0, 100.0])
    return dict(rgb=rgb, H=H, W=W, left=left, right=right_edge, top=top, bottom=bottom,
                ay=ay, by=by, ax=ax, bx=bx, mis=max(mx, my), ymarks=ymarks, xmarks=xmarks)


def y_of(cal, row):
    return float(10 ** (cal["ay"] + cal["by"] * row))


def x_of(cal, col):
    return float(10 ** (cal["ax"] + cal["bx"] * col))


def col_of(cal, x):
    return (np.log10(x) - cal["ax"]) / cal["bx"]
