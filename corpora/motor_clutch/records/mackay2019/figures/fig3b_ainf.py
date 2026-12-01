"""Fig. 3B (p. 7): the dotted black line A^inf(C_P), log-log.

Axes (both log10): find_axes gives three evenly spaced x ticks, matched to the printed labels 10^3,
10^4, 10^5, and four evenly spaced y ticks, matched to 0.1, 0.01, 0.001, 0.0001 um^2 from the top.
Curve: dark ink (gray < 100) inside the plot. The dotted line lies above and left of the solid A*
line everywhere, so in each column its dash is the topmost dark run. Because the dashes leave gaps,
the topmost runs within +-15 columns are collected and a straight line is fitted to their centres
(pixel coordinates); the value is that line at the requested column. The label A^inf is avoided by the
choice of x positions. The interval covers the dash half-height, the largest fit residual, the slope
times the x misfit and the y misfit.
"""
import math

import numpy as np
from boxgraph.digitize import Axis, find_axes

WIN = 15


def _runs(col):
    idx = np.nonzero(col)[0]
    if idx.size == 0:
        return []
    cuts = np.nonzero(np.diff(idx) > 1)[0]
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return [((s + e) / 2 + 0.5, (e - s + 1) / 2) for s, e in zip(starts, ends)]


def _setup(image):
    f = find_axes(image)
    xt, yt = sorted(f.x_ticks), sorted(f.y_ticks)
    if len(xt) != 3 or len(yt) != 4:
        raise ValueError(f"tick count {len(xt)}, {len(yt)}")
    xa = Axis("log10", list(zip(xt, [1e3, 1e4, 1e5])))
    ya = Axis("log10", list(zip(yt, [0.1, 0.01, 0.001, 0.0001])))
    gray = image.astype(float).mean(axis=2)
    mask = gray < 100
    mask[:, : int(f.y_axis_col + 25)] = False
    mask[int(f.x_axis_row - 6):, :] = False
    return f, xa, ya, mask


def read(image, at):
    f, xa, ya, mask = _setup(image)
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        pts = []
        for c in range(col - WIN, col + WIN + 1):
            rs = _runs(mask[:, c])
            if len(rs) >= 2:              # a dash of the dotted line above the solid line
                r = min(rs, key=lambda r: r[0])
                pts.append((c, r[0], r[1]))
        if len(pts) < 4:
            out.append({"x": float(x), "y": None, "note": "too few dashes near this column"})
            continue
        pts = np.array(pts)
        A = np.c_[pts[:, 0] + 0.5 - pc, np.ones(len(pts))]
        coef, *_ = np.linalg.lstsq(A, pts[:, 1], rcond=None)
        slope, centre = coef
        resid = float(np.max(np.abs(A @ coef - pts[:, 1])))
        half = float(np.median(pts[:, 2]))
        h = half + resid + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"{len(pts)} dash columns, fit residual {resid:.1f} px, slope {slope:.2f}"})
    return out
