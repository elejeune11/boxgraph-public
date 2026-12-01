"""Fig. 4A (p. 8): the boundary C_P^‡(C_I) for delta = 1/3 (second of the four black curves from the top).

Axes: find_axes gives evenly spaced x ticks every 100 um^-2 (the labelled ones are every fifth: 500,
1000, ...) and y ticks every 1000 um^-2 (labelled every fifth: 5000, 10000, ...). Counting from the
axis lines (the first x tick right of the y axis is 100, the first y tick above the x axis is 1000;
the axes cross at the labels 0, 0) gives the marks; the fit is checked against all ticks.
Curves: dark ink (gray < 100) away from the axes. In each column the four curves are, from the top,
delta = 0, 1/3, 2/3, 1; the curve read is the K-th dark run from the top (K = 1 here). The words
"Clustered" (between the 1/3 and 2/3 curves) and the delta labels at the right end are avoided by the
choice of x positions; "Unclustered" lies below all four curves. The interval covers the run's
half-height, half a pixel, the slope times the x misfit and the y misfit.
"""
import math

import numpy as np
from boxgraph.digitize import Axis, find_axes

K = 1


def _runs(col):
    idx = np.nonzero(col)[0]
    if idx.size == 0:
        return []
    cuts = np.nonzero(np.diff(idx) > 1)[0]
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return [((s + e) / 2 + 0.5, (e - s + 1) / 2) for s, e in zip(starts, ends)]


def read(image, at):
    f = find_axes(image)
    xt, yt = sorted(f.x_ticks), sorted(f.y_ticks, reverse=True)
    if len(xt) < 20 or len(yt) < 20:
        raise ValueError(f"tick count {len(xt)}, {len(yt)}")
    xa = Axis("linear", [(p, 100.0 * (i + 1)) for i, p in enumerate(xt)])
    ya = Axis("linear", [(p, 1000.0 * (i + 1)) for i, p in enumerate(yt)])
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    gray = image.astype(float).mean(axis=2)
    mask = gray < 100
    mask[:, : int(f.y_axis_col + 25)] = False
    mask[int(f.x_axis_row - 25):, :] = False
    mask[:8, :] = False
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        runs = sorted(_runs(mask[:, col]))
        if len(runs) <= K:
            out.append({"x": float(x), "y": None, "note": f"only {len(runs)} runs in column {col}"})
            continue
        centre, half = runs[K]
        nb = []
        for d in (-3, 3):
            rs = sorted(_runs(mask[:, col + d]))
            nb.append(rs[K][0] if len(rs) > K else None)
        slope = (nb[1] - nb[0]) / 6 if None not in nb else 0.0
        h = half + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"run {K + 1} of {len(runs)} from the top; half-height {half:.1f} px, slope {slope:.2f}"})
    return out
