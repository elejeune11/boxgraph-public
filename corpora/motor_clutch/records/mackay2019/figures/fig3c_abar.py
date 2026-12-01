"""Fig. 3C (p. 7): the thick dotted line A-bar*, the plateau of A* as [Ligand] -> infinity.

Axes. x (log10): find_axes gives three evenly spaced long ticks, matched to the printed labels 10^4,
10^5, 10^6. y (linear): of the tick candidates on the y axis, those that are not the start of a long
horizontal line (the dotted A^inf line also touches the axis) are the 0.01 and 0.005 um^2 ticks; the 0
tick is hidden under the thick A = 0 branch, so the centre row of that solid horizontal line (the
unclustered steady state A = 0, left of the threshold) is the third mark, value 0.
Line: the two dotted horizontal lines are the rows with the most dark (gray < 100) pixels above the
0.01 tick (A^inf) and between the 0.01 and 0.005 ticks (A-bar*). MODE selects what is read:
  abar - the dots of the A-bar* line within +-20 columns of each requested x (left of where the solid
         A* line merges into it); the value is the mean dot centre, the interval the dot half-height
         plus the spread of the centres, half a pixel and the y misfit;
  ainf - the same for the thin dotted A^inf line near the top.
(area and plateau modes read the solid line; see fig3c_area.py.)
"""
import math

import numpy as np
from boxgraph.digitize import Axis, find_axes

MODE = "abar"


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
    xa = Axis("log10", list(zip(major, [1e4, 1e5, 1e6])))
    c0 = int(f.y_axis_col)
    cands = sorted(f.y_ticks + f.y_minor)
    ticks = [r for r in cands if dark[int(r), c0 + 40: c0 + 300].sum() < 20]
    if len(ticks) != 2:
        raise ValueError(f"expected 2 plain y ticks, found {ticks}")
    zero_runs = [r for r in _runs(dark[:, c0 + 40]) if r[0] > ticks[1] + 50 and r[0] < f.x_axis_row - 10]
    if len(zero_runs) != 1:
        raise ValueError("cannot find the A = 0 branch")
    zero = zero_runs[0][0]
    ya = Axis("linear", [(ticks[0], 0.01), (ticks[1], 0.005), (zero, 0.0)])
    counts = dark[: int(ticks[1]), c0 + 20:].sum(axis=1)
    ainf_row = int(np.argmax(counts[: int(ticks[0])]))
    abar_row = int(ticks[0]) + int(np.argmax(counts[int(ticks[0]):]))
    inside = dark.copy()
    inside[:, : c0 + 25] = False
    inside[int(f.x_axis_row - 25):, :] = False
    return f, xa, ya, inside, zero, ainf_row, abar_row


def read(image, at):
    f, xa, ya, inside, zero, ainf_row, abar_row = _setup(image)
    my = max(ya.residual_px, 0.5)
    row = ainf_row if MODE == "ainf" else abar_row
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        pts = []
        for c in range(col - 20, col + 21):
            for r in _runs(inside[:, c]):
                if abs(r[0] - row) < 15:
                    pts.append((r[0], r[1]))
        if len(pts) < 3:
            out.append({"x": float(x), "y": None, "note": "no dots near this column"})
            continue
        pts = np.array(pts)
        centre = float(pts[:, 0].mean())
        half = float(pts[:, 1].max()) + float(np.ptp(pts[:, 0])) / 2
        h = half + 0.5 + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"{len(pts)} dot columns, spread {np.ptp(pts[:, 0]):.1f} px"})
    return out
