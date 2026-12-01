"""Fig. 4B (p. 8): the stable clustered branch A*(C_I) for cooperativity n = 2 (second curve from the bottom).

Axes: find_axes gives evenly spaced x ticks every 200 um^-2 and y ticks every 0.0005 um^2. The last x
tick is under the printed label 5000 and the others are counted back from it (the labels 1000-4000
fall on every fifth tick); the x axis line is level with the label 0.000 and the y ticks are counted
up from it in steps of the median tick spacing.
Curves: dark ink (gray < 100) away from the axes. In each column the curves are, from the bottom,
n = 1, 2, 4, 8, 32; the curve read is the K-th dark run from the bottom (K = 1 here). The labels
n = ... sit next to their curves and are avoided by the choice of x positions, as are the places
where neighbouring curves merge. The interval covers the run's half-height, half a pixel, the slope
times the x misfit and the y misfit.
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
    if len(xt) < 15 or len(yt) < 15:
        raise ValueError(f"tick count {len(xt)}, {len(yt)}")
    n = len(xt)
    xa = Axis("linear", [(p, 5000.0 - 200.0 * (n - 1 - i)) for i, p in enumerate(xt)])
    step = float(np.median(np.diff(sorted(yt))))
    ya = Axis("linear", [(p, 0.0005 * round((f.x_axis_row - p) / step)) for p in yt])
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    gray = image.astype(float).mean(axis=2)
    mask = gray < 100
    mask[:, : int(f.y_axis_col + 25)] = False
    mask[int(f.x_axis_row - 25):, :] = False
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        runs = sorted(_runs(mask[:, col]), reverse=True)     # bottom first
        if len(runs) <= K:
            out.append({"x": float(x), "y": None, "note": f"only {len(runs)} runs in column {col}"})
            continue
        centre, half = runs[K]
        nb = []
        for d in (-3, 3):
            rs = sorted(_runs(mask[:, col + d]), reverse=True)
            nb.append(rs[K][0] if len(rs) > K else None)
        slope = (nb[1] - nb[0]) / 6 if None not in nb else 0.0
        h = half + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"run {K + 1} of {len(runs)} from the bottom; half-height {half:.1f} px, slope {slope:.2f}"})
    return out
