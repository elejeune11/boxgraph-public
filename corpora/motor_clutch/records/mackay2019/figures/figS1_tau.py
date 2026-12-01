"""Fig. S1 (p. 24): <tau(f)> against f, the single black curve.

Axes: the axis lines and their tick marks are found in the image (boxgraph.digitize.find_axes);
the seven long ticks of each axis are matched to the printed labels 0-60 pN and 0-30 s.
The curve is the only dark ink inside the plot box away from the tick marks; at each requested
force the centre of the dark run in that column is taken, and the interval covers the run's
half-height, half a pixel, the slope times the x calibration misfit, and the y calibration misfit.
"""
import math

import numpy as np
from boxgraph.digitize import Axis, find_axes

X_LABELS = [0, 10, 20, 30, 40, 50, 60]   # pN, left to right
Y_LABELS = [0, 5, 10, 15, 20, 25, 30]    # s, bottom to top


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
    if len(f.x_ticks) != len(X_LABELS) or len(f.y_ticks) != len(Y_LABELS):
        raise ValueError(f"expected 7 labelled ticks per axis, found {len(f.x_ticks)} and {len(f.y_ticks)}")
    xa = Axis("linear", list(zip(sorted(f.x_ticks), X_LABELS)))
    ya = Axis("linear", list(zip(sorted(f.y_ticks, reverse=True), Y_LABELS)))
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    gray = image.astype(float).mean(axis=2)
    mask = gray < 128
    c0, r0, c1, r1 = f.box
    mask[:, : int(f.y_axis_col + 30)] = False          # the y axis and its inward ticks
    mask[int(f.x_axis_row - 30):, :] = False           # the x axis and its inward ticks
    mask[: int(r0) + 2, :] = False
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        runs = _runs(mask[:, col])
        if len(runs) != 1:
            out.append({"x": float(x), "y": None, "note": f"{len(runs)} dark runs in column {col}"})
            continue
        centre, half = runs[0]
        left, right = _runs(mask[:, col - 3]), _runs(mask[:, col + 3])
        slope = (right[0][0] - left[0][0]) / 6 if len(left) == 1 and len(right) == 1 else 0.0
        h = half + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"run half-height {half:.1f} px, slope {slope:.2f} px/px"})
    return out
