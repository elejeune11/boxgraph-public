"""Fig. 3C (p. 7): the solid black stable branch A*([Ligand]) right of the threshold [Ligand]^‡.

Axes. x (log10): find_axes gives three evenly spaced long ticks, matched to the printed labels 10^4,
10^5, 10^6 (the short tick further left is the unlabelled [Ligand]^‡ mark and is not used; the axis line
is the label 10^1 and is not used). y (linear): of the tick candidates on the y axis, those that are
not the start of a long horizontal line (the dotted A^inf line also touches the axis) are the 0.01 and
0.005 um^2 ticks; the 0 tick is hidden under the thick A = 0 branch, so the centre row of that solid
horizontal line (the unclustered steady state A = 0, left of the threshold) is the third mark, value 0.
Curve: dark ink (gray < 100). MODE selects what is read:
  area    - the rising solid line, below the dotted A-bar* line (+-20 rows around it masked) and above
            the dashed A = 0 line (masked); the topmost remaining run (the label A* lies below the line);
  plateau - the solid line where it has merged with the dotted A-bar* line (large [Ligand]); the run
            nearest the dotted line's row, its full extent as the interval;
  abar    - the dotted A-bar* line left of the threshold (its dots within +-20 columns);
  ainf    - the thin dotted A^inf line near the top (its dots within +-20 columns).
The interval covers the run's half-height (or the spread of the dots), half a pixel, the slope times
the x misfit and the y misfit.
"""
import math

import numpy as np
from boxgraph.digitize import Axis, find_axes

MODE = "area"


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
    # the two dotted horizontal lines: rows with many dark pixels, above the 0.005 tick
    counts = dark[: int(ticks[1]), c0 + 20:].sum(axis=1)
    ainf_row = int(np.argmax(counts[: int(ticks[0])]))
    abar_row = int(ticks[0]) + int(np.argmax(counts[int(ticks[0]):]))
    inside = dark.copy()
    inside[:, : c0 + 25] = False
    inside[int(f.x_axis_row - 25):, :] = False
    return f, xa, ya, inside, zero, ainf_row, abar_row


def _value(ya, centre, h):
    a, b = ya.to_value(centre - h), ya.to_value(centre + h)
    return ya.to_value(centre), min(a, b), max(a, b)


def read(image, at):
    f, xa, ya, inside, zero, ainf_row, abar_row = _setup(image)
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        if MODE in ("area", "plateau"):
            m = inside.copy()
            m[int(zero - 20): int(zero + 20), :] = False
            m[: ainf_row + 20, :] = False
            if MODE == "area":
                m[abar_row - 20: abar_row + 20, :] = False
                runs = _runs(m[:, col])
                pick = (lambda rs: min(rs, key=lambda r: r[0])) if runs else None
            else:
                runs = [r for r in _runs(m[:, col]) if abs(r[0] - abar_row) < 30]
                pick = (lambda rs: min(rs, key=lambda r: abs(r[0] - abar_row))) if runs else None
            if not runs:
                out.append({"x": float(x), "y": None, "note": f"no run in column {col}"})
                continue
            centre, half = pick(runs)
            nb = [_runs(m[:, col + d]) for d in (-3, 3)]
            slope = 0.0
            if nb[0] and nb[1]:
                slope = (min(nb[1], key=lambda r: abs(r[0] - centre))[0]
                         - min(nb[0], key=lambda r: abs(r[0] - centre))[0]) / 6
            h = half + 0.5 + abs(slope) * mx + my
            note = f"half-height {half:.1f} px, slope {slope:.2f}"
        else:
            row = ainf_row if MODE == "ainf" else abar_row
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
            note = f"{len(pts)} dot columns, spread {np.ptp(pts[:, 0]):.1f} px"
        y, lo, hi = _value(ya, centre, h)
        out.append({"x": float(x), "y": y, "lo": lo, "hi": hi, "px": [pc, centre],
                    "px_lo": centre - h, "px_hi": centre + h, "note": note})
    return out
