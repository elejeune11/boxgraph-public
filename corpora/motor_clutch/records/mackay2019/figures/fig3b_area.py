"""Fig. 3B (p. 7): the solid black stable branch A*(C_P), log-log.

Axes (both log10): find_axes gives three evenly spaced x ticks, matched to the printed labels 10^3,
10^4, 10^5, and four evenly spaced y ticks, matched to 0.1, 0.01, 0.001, 0.0001 um^2 from the top.
Curve: dark ink (gray < 100) inside the plot, away from the axes. The solid line lies below and right
of the dotted A^inf line everywhere, so in each column it is the lowest dark run (the open circle at
C_P^‡ and the label A* are avoided by the choice of x positions). The interval covers the run's
half-height, half a pixel, the slope times the x misfit and the y misfit.
"""
import math

import numpy as np
from boxgraph.digitize import Axis, find_axes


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
    mask[int(f.x_axis_row - 40):, :] = False      # the axis and its inward ticks
    return f, xa, ya, mask


def read(image, at):
    f, xa, ya, mask = _setup(image)
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        runs = _runs(mask[:, col])
        if not runs:
            out.append({"x": float(x), "y": None, "note": f"no dark run in column {col}"})
            continue
        centre, half = max(runs, key=lambda r: r[0])
        left, right = _runs(mask[:, col - 3]), _runs(mask[:, col + 3])
        slope = 0.0
        if left and right:
            slope = (max(r[0] for r in right) - max(r[0] for r in left)) / 6
        h = half + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"lowest of {len(runs)} runs; half-height {half:.1f} px, slope {slope:.2f}"})
    return out
