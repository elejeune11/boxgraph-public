"""Fig. 5A (p. 9): the solid black stable clustered branch A*([Ligand]) right of its threshold.

Axes (linear): find_axes gives the three x ticks under the printed labels -200, 100, 400 um^-2 and the
three y ticks beside 0.002, 0.004, 0.006 um^2 (matched bottom to top). The y axis crosses the x axis
at [Ligand] = 0 and is not used as a mark.
Curve: COLOR selects the ink. black: gray < 100; gray: gray level 140-215, eroded with a 3 x 3 square
to drop antialiased fringes of black ink (1 px added back to the half-height). Rows within 30 px of
the A = 0 line (the unclustered branch, the dotted unstable branch and the x axis) and columns within
15 px of the y axis are masked. At each requested x the run of that colour in the column is the value;
the interval covers its half-height, half a pixel, the slope times the x misfit and the y misfit.
"""
import math

import numpy as np
from scipy import ndimage
from boxgraph.digitize import Axis, find_axes

COLOR = "black"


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
    if len(xt) != 3 or len(yt) != 3:
        raise ValueError(f"tick count {len(xt)}, {len(yt)}")
    xa = Axis("linear", list(zip(xt, [-200.0, 100.0, 400.0])))
    ya = Axis("linear", list(zip(yt, [0.002, 0.004, 0.006])))
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    gray = image.astype(float).mean(axis=2)
    if COLOR == "black":
        mask, grow = gray < 100, 0.0
    else:
        mask = ndimage.binary_erosion((gray > 140) & (gray < 215), structure=np.ones((3, 3), bool))
        grow = 1.0
    zero_row = ya.to_pixel(0.0)
    mask[int(zero_row - 30):, :] = False
    mask[:, int(f.y_axis_col - 15): int(f.y_axis_col + 16)] = False
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        runs = _runs(mask[:, col])
        if len(runs) != 1:
            out.append({"x": float(x), "y": None, "note": f"{len(runs)} runs in column {col}"})
            continue
        centre, half = runs[0]
        half += grow
        l, r = _runs(mask[:, col - 3]), _runs(mask[:, col + 3])
        slope = (r[0][0] - l[0][0]) / 6 if len(l) == 1 and len(r) == 1 else 0.0
        h = half + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"half-height {half:.1f} px, slope {slope:.2f}"})
    return out
