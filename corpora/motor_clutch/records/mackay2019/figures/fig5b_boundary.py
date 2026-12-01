"""Fig. 5B (p. 9): the solid black boundary Kon([Ligand]) between region 1 (below) and region 2 (above).

Axes (both log10): find_axes gives the x ticks under the printed labels 10^1, 10^2, 10^3, 10^4 (the
10^5 tick is not found and not needed) and the y ticks beside 10^(1/2), 10^0, 10^(-1/2), 10^-1
(matched top to bottom).
Curve: dark ink (gray < 100) away from the axes. The dotted line, the region digits 2-4 and the black
asterisk lie above the curve, so in each column the curve is the lowest dark run (the digit 1, which
lies below the curve near 10^3, is avoided by the choice of x positions). The interval covers the run's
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


def read(image, at):
    f = find_axes(image)
    xt, yt = sorted(f.x_ticks), sorted(f.y_ticks)
    if len(xt) != 4 or len(yt) != 4:
        raise ValueError(f"tick count {len(xt)}, {len(yt)}")
    xa = Axis("log10", list(zip(xt, [1e1, 1e2, 1e3, 1e4])))
    ya = Axis("log10", list(zip(yt, [10 ** 0.5, 1.0, 10 ** -0.5, 0.1])))
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    gray = image.astype(float).mean(axis=2)
    mask = gray < 100
    mask[:, : int(f.y_axis_col + 25)] = False
    mask[int(f.x_axis_row - 6):, :] = False
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        runs = _runs(mask[:, col])
        if not runs:
            out.append({"x": float(x), "y": None, "note": f"no dark run in column {col}"})
            continue
        centre, half = max(runs, key=lambda r: r[0])
        l, r = _runs(mask[:, col - 3]), _runs(mask[:, col + 3])
        slope = (max(r)[0] - max(l)[0]) / 6 if l and r else 0.0
        h = half + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"lowest of {len(runs)} runs; half-height {half:.1f} px, slope {slope:.2f}"})
    return out
