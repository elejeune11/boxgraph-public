"""Fig. 3A (p. 7): the solid black stable branch A*(C_I) to the right of the threshold C_I^‡.

Axes. x (log10): find_axes gives three evenly spaced long ticks, matched to the printed labels 10^2,
10^4, 10^6, and a short tick midway between the last two, the label 10^5 (the other short tick is the
unlabelled C_I^‡ mark and is not used). The axis line itself is the label 1 (10^0) and is used as a
check, not as a mark. y (linear): the two ticks found are 0.01 and 0.005 um^2; the 0 tick is hidden
under the thick A = 0 branch, so the centre row of that horizontal solid line (the unclustered steady
state A = 0, left of C_I^‡) is used as the third mark, value 0.
Curve: dark ink (gray < 100). The dotted A^inf line (the row near the top with the most dark pixels)
and the dashed unstable branch along A = 0 are masked out (+-20 px around each). At each requested x
the dark run in that column is the value; the interval covers its half-height, half a pixel, the slope
times the x misfit and the y misfit.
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
    gray = image.astype(float).mean(axis=2)
    dark = gray < 100
    major = sorted(f.x_ticks)
    if len(major) != 3:
        raise ValueError(f"expected 3 long x ticks, found {major}")
    mid = (major[1] + major[2]) / 2
    m5 = [c for c in f.x_minor if abs(c - mid) < 4]
    if len(m5) != 1:
        raise ValueError("no tick for 10^5")
    xa = Axis("log10", [(major[0], 1e2), (major[1], 1e4), (m5[0], 1e5), (major[2], 1e6)])
    yt = sorted(f.y_ticks)
    if len(yt) != 2:
        raise ValueError(f"expected 2 y ticks, found {yt}")
    # the A = 0 branch: the thick horizontal run just right of the y axis, below the 0.005 tick
    c0 = int(f.y_axis_col) + 40
    zero_runs = [r for r in _runs(dark[:, c0]) if r[0] > yt[1] + 50 and r[0] < f.x_axis_row - 10]
    if len(zero_runs) != 1:
        raise ValueError("cannot find the A = 0 branch")
    zero = zero_runs[0][0]
    ya = Axis("linear", [(yt[0], 0.01), (yt[1], 0.005), (zero, 0.0)])
    top = dark[: int(yt[0]), int(f.y_axis_col) + 20:]
    dotted = int(np.argmax(top.sum(axis=1)))
    mask = dark.copy()
    mask[:, : int(f.y_axis_col + 25)] = False
    mask[int(f.x_axis_row - 25):, :] = False
    mask[max(0, dotted - 20): dotted + 20, :] = False
    mask[int(zero - 20): int(zero + 20), :] = False
    return f, xa, ya, mask


def read(image, at):
    f, xa, ya, mask = _setup(image)
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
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
                    "note": f"half-height {half:.1f} px, slope {slope:.2f}"})
    return out
