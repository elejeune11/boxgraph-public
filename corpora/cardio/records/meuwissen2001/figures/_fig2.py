"""Shared reading code for Fig. 2 (PDF p. 3), both panels scanned rasters rendered at 1200 dpi.

  A: histogram of h-MRv over the 150 target vessels (open bars, bins 0.5 wide from 0 to 5), with a
     normal curve drawn over it (parameters not printed) and the electrical-analog inset (top right).
  B: relative frequency of h-MRv in group A (open bars) and group B (black bars), bins 0.5 wide; each
     bin's black bar is drawn over the left part of its open bar, so a group A bar is read in the
     bin's right part and a group B bar in its left part; vertical dashed (A) and solid (B) lines mark
     the group medians.

Calibration, all from the image (ink is gray < 128):
- y axis: the leftmost group of columns with ink over 40% of the height; x axis: the lowest group of rows
  with ink over 40% of the width.
- x ticks: columns where ink hangs below the x axis by at least a quarter of the longest such run; y
  ticks: rows where ink stands left of the y axis by at least 40% of the longest such run (the lowest
  is on the x axis line and is taken there). Matched in order to the printed tick values passed by each
  reading (Fig. 2A: x every 0.25 from 0 to 5, labels every 0.5; y every 5 from 0 to 40, labels every 10.
  Fig. 2B: x every 0.5 from 0 to 5; y every 0.05 from 0 to 0.4, labels every 0.1). Straight-line fits;
  the largest misfit (px) is reported and added to every interval.
"""
import numpy as np


def groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def run_len(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def runs(v):
    """(start, end) of runs of True (end inclusive)."""
    out = []
    for g in groups(np.flatnonzero(v)):
        out.append((g[0], g[-1]))
    return out


def _fit(pos, labels, what):
    if len(pos) != len(labels):
        raise ValueError(f"{what}: {len(pos)} ticks found for {len(labels)} labels: {pos}")
    p = np.array(pos, float)
    v = np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis


def ink(image):
    g = np.asarray(image, float)[..., :3].mean(axis=2)
    return g < 128


def calibrate(d, xlabels, ylabels):
    H, W = d.shape
    yc = groups(np.flatnonzero(d.sum(0) > 0.4 * H))[0]
    xr = groups(np.flatnonzero(d.sum(1) > 0.4 * W))[-1]
    below = np.array([run_len(d[xr[-1] + 1:, c]) for c in range(W)])
    below[: yc[0] - 3] = 0
    xt = [float(np.mean(g)) for g in groups(np.flatnonzero(below >= 0.25 * below.max()))]
    xa, xb, xm = _fit(xt, xlabels, "x axis")
    left = np.array([run_len(d[r, : yc[0]][::-1]) for r in range(H)])
    left[xr[0] - 3:] = 0
    yt = [float(np.mean(g)) for g in groups(np.flatnonzero(left >= 0.4 * left.max()))]
    yt = [t for t in yt if abs(t - float(np.mean(xr))) > 12]
    yt.append(float(np.mean(xr)))
    yt = sorted(yt, reverse=True)
    ya, yb, ym = _fit(yt, ylabels, "y axis")
    lw = len(xr)  # line thickness, px
    return dict(yc=yc, xr=xr, xa=xa, xb=xb, xm=xm, ya=ya, yb=yb, ym=ym, nx=len(xt), ny=len(yt), lw=lw,
                col=lambda x: (x - xa) / xb, row=lambda y: (y - ya) / yb)


def point(cal, x, row, half_px, note):
    y = cal["ya"] + cal["yb"] * row
    h = half_px * abs(cal["yb"])
    col = cal["col"](x)
    return {"x": float(x), "y": float(y), "lo": float(y - h), "hi": float(y + h), "px": [float(col), float(row)],
            "px_lo": float(row + half_px), "px_hi": float(row - half_px),
            "note": note + f"; calibration {cal['nx']} x ticks, {cal['ny']} y ticks, misfit "
                           f"{max(cal['xm'], cal['ym']):.2f} px"}
