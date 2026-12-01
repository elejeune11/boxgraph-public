"""Fig. 2C (p. 5): the gray line, the cumulative distribution of Nin/A.

Axes: find_axes locates the axis lines and ticks. The three x ticks are matched to the printed labels
7000, 12000, 17000 um^-2. The y axis has evenly spaced ticks every 0.05; the lowest is level with the
label 0.0 and every fourth carries a label (0.2, 0.4, ...), so they are matched to 0.00, 0.05, ..., from
the bottom.
Curve: the gray line is the ink with gray level 140-215, eroded with a 3 x 3 square to drop the
antialiased fringe of the black line (1 px is added back to the half-height). At each requested x the
centre of the gray run in that column is the value; the interval covers its half-height, half a pixel,
the slope times the x misfit and the y misfit. Where the black line crosses the gray one the column is
reported as unreadable.
"""
import math

import numpy as np
from boxgraph.digitize import Axis, find_axes

X_LABELS = [7000, 12000, 17000]
COLOR = "gray"


def _axes(image):
    f = find_axes(image)
    if len(f.x_ticks) != len(X_LABELS) or len(f.y_ticks) < 20:
        raise ValueError(f"tick count {len(f.x_ticks)}, {len(f.y_ticks)}")
    xa = Axis("linear", list(zip(sorted(f.x_ticks), X_LABELS)))
    ya = Axis("linear", [(p, 0.05 * i) for i, p in enumerate(sorted(f.y_ticks, reverse=True))])
    return f, xa, ya


def _runs(col):
    idx = np.nonzero(col)[0]
    if idx.size == 0:
        return []
    cuts = np.nonzero(np.diff(idx) > 1)[0]
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return [((s + e) / 2 + 0.5, (e - s + 1) / 2) for s, e in zip(starts, ends)]


def _mask(image, f):
    from scipy import ndimage
    gray = image.astype(float).mean(axis=2)
    if COLOR == "black":
        m = gray < 100
        grow = 0.0
    else:
        m = ndimage.binary_erosion((gray > 140) & (gray < 215), structure=np.ones((3, 3), bool))
        grow = 1.0
    m[:, : int(f.y_axis_col + 30)] = False
    m[int(f.x_axis_row - 6):, :] = False
    m[: int(f.box[1]) + 2, :] = False
    return m, grow


def read(image, at):
    f, xa, ya = _axes(image)
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    mask, grow = _mask(image, f)
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        runs = _runs(mask[:, col])
        if len(runs) != 1:
            out.append({"x": float(x), "y": None, "note": f"{len(runs)} runs of the line's colour in column {col}"})
            continue
        centre, half = runs[0]
        half += grow
        left, right = _runs(mask[:, col - 3]), _runs(mask[:, col + 3])
        slope = (right[0][0] - left[0][0]) / 6 if len(left) == 1 and len(right) == 1 else 0.0
        h = half + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"half-height {half:.1f} px, slope {slope:.2f}"})
    return out
