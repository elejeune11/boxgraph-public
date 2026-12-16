"""Fig. 15 (p. 7): shared calibration and curve reading for panels (a) and (b).

Calibration, all from the image:
- The x axis is the band of rows most of whose pixels are dark in the lower half of the crop; the
  y axis the darkest column band in the left half.
- x ticks are the short marks standing above the x axis (6+ dark px in the 24 rows above it; the scan is coarse and the ticks are broken); there are five,
  matched in order to the printed labels 2, 4, 6, 8, 10 (mu).
- y ticks are the short marks to the right of the y axis, found as dips of the mean grey level in a
  10-px band beside the axis (some ticks are faint; a dip must be at most 24 rows tall and 25 grey
  levels below the paper, which drops the arrowhead at the top of the axis and specks); the marks
  that fall on whole multiples of the median spacing are kept and numbered from
  the x axis, whose row is the printed label 0, upward in steps of `y_step` (1 for theta in (a),
  4 for pulse height in (b)).
- Each axis is a least-squares line through its marks; the largest residual is the misfit.

Curves: the two branches are separated at the column of mu = 10, where the stable branch is the
topmost dark run inside the plot and the unstable branch the lowest one above the x axis. Each is
then followed leftward column by column (boxgraph.digitize.trace), and read at the requested mu as
the centre of the traced run. The 95% interval is the run's half-height (line plus the plotted dot)
plus the y misfit, plus the x misfit times the local slope.
"""
import numpy as np
from boxgraph import digitize as dg


def _groups(idx, gap=3):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def _fit(px, val):
    b, a = np.polyfit(px, val, 1)  # val = a + b px
    mis_px = float(np.max(np.abs(px - (val - a) / b)))
    return a, b, mis_px


def calibrate(image, y_step):
    g = image.astype(float).mean(axis=2)
    dk = g < dg.dark_threshold(g)
    H, W = dk.shape
    frac_r = dk.mean(axis=1)
    lower = np.arange(H // 2, H)
    ax_rows = [r for r in lower if frac_r[r] > 0.5]
    ax_rows = max(_groups(ax_rows, 1), key=len)
    r0, r1 = ax_rows[0], ax_rows[-1]
    axis_row = (r0 + r1) / 2 + 0.5
    frac_c = dk[: H // 2 + H // 4].mean(axis=0)
    left = np.arange(0, W // 2)
    ax_cols = [c for c in left if frac_c[c] > 0.4]
    ax_cols = max(_groups(ax_cols, 1), key=len)
    c0, c1 = ax_cols[0], ax_cols[-1]
    # x ticks: marks standing 8-30 px above the axis
    up = dk[r0 - 24:r0, :].sum(axis=0)
    xs = [c for c in range(c1 + 5, W) if up[c] >= 6]
    xt = np.array([np.mean(gr) + 0.5 for gr in _groups(xs) if len(gr) <= 12])
    if len(xt) != 5:
        raise ValueError(f"expected 5 x ticks, found {len(xt)}: {xt}")
    xl = np.array([2.0, 4.0, 6.0, 8.0, 10.0])
    ax_, bx, misx = _fit(xt, xl)
    # y ticks: dips of the grey level in a band right of the axis
    band = g[:, c1 + 2:c1 + 12].mean(axis=1)
    base = float(np.median(band[: r0 - 20]))
    ys = [r for r in range(5, r0 - 20) if band[r] < base - 12]
    cands = [float(np.average(np.array(gr) + 0.5, weights=base - band[gr])) for gr in _groups(ys)
             if len(gr) <= 24 and band[gr].min() < base - 25]
    allp = np.array(sorted(cands) + [axis_row])
    step = float(np.median(np.diff(allp)))
    k = (axis_row - allp) / step
    reg = [p for p, kk in zip(allp[:-1], k[:-1]) if abs(kk - round(kk)) < 0.15 and round(kk) >= 1]
    yt = np.array(sorted(reg) + [axis_row])
    yl = np.round((axis_row - yt) / step) * y_step
    ay, by, misy = _fit(yt, yl)
    return dict(dk=dk, axis_row=axis_row, r0=r0, c1=c1, ax=ax_, bx=bx, misx=misx, ay=ay, by=by, misy=misy,
                xt=xt, yt=yt, yl=yl)


def read_branch(image, at, y_step, branch):
    cal = calibrate(image, y_step)
    dk = cal["dk"].copy()
    r0, c1 = cal["r0"], cal["c1"]
    dk[r0 - 6:, :] = False  # drop the x axis and below
    dk[:, : c1 + 14] = False  # drop the y axis and its ticks
    col = lambda mu: (mu - cal["ax"]) / cal["bx"]  # noqa: E731
    seed_c = int(round(col(10.0))) + 25
    runs = dg._column_center(dk, seed_c)
    runs = [r for r in runs if r[1] >= 2]
    if len(runs) < 2:
        raise ValueError(f"expected two branches at mu = 10, found {runs}")
    seed_r = runs[0][0] if branch == "stable" else runs[-1][0]
    path = dg.trace(dk, (seed_c, seed_r), max_gap=10)
    out = []
    note0 = (f"x ticks at {np.round(cal['xt'], 1).tolist()} px = 2..10, misfit {cal['misx']:.1f} px; "
             f"y marks at {np.round(cal['yt'], 1).tolist()} px = {cal['yl'].tolist()}, misfit {cal['misy']:.1f} px")
    for a in at:
        c = col(float(a))
        ci = int(round(c))
        if ci not in path:
            out.append({"x": float(a), "y": None, "note": "branch not traced at this column; " + note0})
            continue
        centre, half, amb = path[ci]
        nb = [path[k][0] for k in (ci - 15, ci + 15) if k in path]
        slope = abs(nb[1] - nb[0]) / 30 if len(nb) == 2 else 0.0
        e_px = half + cal["misy"] + slope * cal["misx"] + 0.5
        y = cal["ay"] + cal["by"] * centre
        lo = cal["ay"] + cal["by"] * (centre + e_px)
        hi = cal["ay"] + cal["by"] * (centre - e_px)
        out.append({"x": float(a), "y": float(y), "lo": float(min(lo, hi)), "hi": float(max(lo, hi)),
                    "px": [float(c), float(centre)], "px_lo": float(centre - e_px), "px_hi": float(centre + e_px),
                    "note": ("crossing, ambiguous; " if amb else "") + f"{branch} branch, run half-height "
                            f"{half:.1f} px; " + note0})
    return out
