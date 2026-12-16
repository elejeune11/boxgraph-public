"""Fig. 7 (p. 7): deflected configurations y(x) at a total deformation of 2 percent. Shared by the
fig7_*.py reading files. The figure is a low-resolution raster (rendered here at 600 dpi).

Everything is found in the image:
- the plot box: the left axis (a column dark over most of the crop) and the bottom axis (a row dark
  over most of the crop);
- the y ticks: just left of the axis, eleven evenly spaced marks, matched to the printed labels
  0.00 ... 0.10 (labels every 0.02, minor ticks in between);
- the x ticks: below the axis only the longest marks survive the raster (they sit under the printed
  labels 0.0, 0.4, 0.6 and 1.0); the first and last are 0.0 and 1.0, the others are matched to the
  nearest tenth and all are fitted by a straight line (misfit reported);
- the curves: dark pixels inside the box, with the legend (a framed box) blanked; the gaps of the
  dashed k_s = 500 curve are not bridged (a column that falls in a gap shows one curve fewer and
  is not read); runs closer than GAP px are joined.

A curve is identified at each x by the number of curves crossing that column and its rank from the
top, as seen in the image (given per position in the reading file).
"""
import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("fig56_common", Path(__file__).with_name("fig56_common.py"))
_c = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_c)

DARK = 180
GAP = 5


def calibrate(d):
    H, W = d.shape
    vlen = np.array([_c._longest(d[:, c]) for c in range(W)])
    xl = int(np.flatnonzero(vlen > 0.5 * H).min())
    hlen = np.array([_c._longest(d[r, :]) for r in range(H)])
    rows = np.flatnonzero(hlen > 0.5 * W)
    yt, yb = int(rows.min()), int(rows.max())
    yr = np.array([(a + b) / 2 for a, b in _c._runs(d[:, xl - 2])])
    yr = yr[(yr > yt - 10) & (yr < yb + 10)]
    assert len(yr) == 11, yr
    ylab = np.round(np.linspace(0.10, 0.0, 11), 2)
    yfit = _c._fit(yr, ylab)
    xc = np.array([(a + b) / 2 for a, b in _c._runs(d[yb + 18, :])])
    xc = xc[xc > xl - 10]
    frac = (xc - xc[0]) / (xc[-1] - xc[0])
    xlab = np.round(frac * 10) / 10
    ax, bx = np.polyfit(xlab, xc, 1)   # column = ax * x + bx
    xmis = float(np.max(np.abs(ax * xlab + bx - xc)))
    xr = int(np.flatnonzero(vlen > 0.5 * H).max())
    return (xl, xr, yt, yb), (float(ax), float(bx), xmis), yfit, xlab


def curves(d, box):
    xl, xr, yt, yb = box
    inner = np.zeros_like(d)
    inner[yt + 8:yb - 7, xl + 8:xr - 7] = d[yt + 8:yb - 7, xl + 8:xr - 7]
    # legend: its left edge is the only long vertical line inside the box (no curve is vertical over
    # a third of the box height); blank from there to the right, down to the end of that line
    H = yb - yt
    for col in range(xl + 10, xr - 10):
        r = _c._runs(inner[:, col])
        long = [(a, b) for a, b in r if b - a > H / 3]
        if long:
            a, b = long[0]
            inner[:b + 20, col - 8:] = False
            break
    return inner


def merged_runs(line, gap=GAP):
    """Runs of a column, with runs closer than gap px joined (the raster blurs a line into
    several shades, and the dashed curve shows a dash and its shadow)."""
    out = []
    for a, b in _c._runs(line):
        if out and a - out[-1][1] <= gap:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def read_ranked(image, at, spec):
    d = image.mean(axis=2) < DARK
    box, (ax, bx, xmis), (ay, by, ymis), xlab = calibrate(d)
    c = curves(d, box)
    out = []
    for x in at:
        if x not in spec:
            out.append({"x": x, "y": None, "note": "no curve identification for this position"})
            continue
        n, k = spec[x]
        col = int(round(ax * x + bx))
        runs = merged_runs(c[:, col])
        if len(runs) != n:
            out.append({"x": x, "y": None, "note": f"{len(runs)} curves cross this column, not {n}"})
            continue
        a, b = runs[k]
        row = (a + b) / 2
        # raster lines are blurred over about 3 px and carry markers: half the run, 2 px for the
        # blur, the y misfit, and the x misfit (plus half a pixel) times the rise per column
        half = (b - a) / 2 + 2.0 + ymis + max(b - a - 2, 1) * (xmis + 0.5)
        y = ay * row + by
        lo, hi = sorted([ay * (row + half) + by, ay * (row - half) + by])
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [col, float(row)], "px_lo": float(row - half), "px_hi": float(row + half),
                    "note": f"curve {k + 1} of {n} from the top; rows {a}-{b}; x ticks matched to {list(xlab)}; calib misfit x {xmis:.1f}px y {ymis:.1f}px"})
    return out


def runs_at(image, xs):
    d = image.mean(axis=2) < DARK
    box, (ax, bx, xmis), (ay, by, ymis), xlab = calibrate(d)
    c = curves(d, box)
    res = {}
    for x in xs:
        col = int(round(ax * x + bx))
        res[x] = [(round(ay * (a + b) / 2 + by, 4), b - a) for a, b in merged_runs(c[:, col])]
    return box, (ax, bx, xmis), (ay, by, ymis), xlab, res
