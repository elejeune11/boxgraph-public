"""Fig. 2 (PDF p. 3): the green dashed guide lines that mark k-bar_0 and sigma-bar_0 for F-bar = 3.

Calibration: as for the curves (_fig2.py): linear axes, frame sides k-bar 0 and 2.5, sigma-bar 4
and -2, and the long ticks between them matched in order; the rms misfit widens the interval.

Guides, in the F-bar = 3 green (within 60 in RGB of rgb(40, 136, 72), as the curve):
- k-bar_0 is the vertical dashed line. In the rows from sigma-bar = -0.3 down to -1.9 and the
  columns from k-bar = 0.8 to 1.5, no curve of that colour passes (the F-bar = 3 curve is above
  sigma-bar = 0 there), so the green there is the guide and its "k-bar_0" label. The guide is the
  run of columns whose green count is at least half the largest count (the label's strokes are
  short); its centre is k-bar_0, +- half its width + 2 px + twice the x rms.
- sigma-bar_0 is the horizontal dashed line, found the same way by rows, in the columns from
  k-bar = 0.03 to 0.35 (left of every curve, below the "sigma-bar_0" label) and the rows from
  sigma-bar = 0.5 to 1.5.
`at` holds the F-bar of the guides (3); the value returned at it is k-bar_0 or sigma-bar_0.
"""
import importlib.util
from pathlib import Path

import numpy as np


def _load(name):
    spec = importlib.util.spec_from_file_location("draux2026_" + name, Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


GREEN = (40, 136, 72)


def _cal(D, F2, dk, fr):
    top, bottom, left, right = fr
    xs = [0.5, 1.0, 1.5, 2.0]
    xe = [left + (right - left) * v / 2.5 for v in xs]
    xf = F2._near([p for p, n in D.ticks(dk, fr, "bottom") if 40 <= n < 60], xe)
    ys = [3.0, 2.0, 1.0, 0.0, -1.0]
    ye = [top + (bottom - top) * (4 - v) / 6.0 for v in ys]
    yf = F2._near([p for p, n in D.ticks(dk, fr, "left") if 40 <= n < 60], ye)
    xpx = [left] + [p for p in xf if p is not None] + [right]
    xv = [0.0] + [v for v, p in zip(xs, xf) if p is not None] + [2.5]
    ypx = [top] + [p for p in yf if p is not None] + [bottom]
    yv = [4.0] + [v for v, p in zip(ys, yf) if p is not None] + [-2.0]
    if len(xpx) < 5 or len(ypx) < 6:
        raise RuntimeError(f"Fig. 2: too few ticks matched: x {xf}, y {yf}")
    return D.Axis(xpx, xv, False), D.Axis(ypx, yv, False)


def _line(counts, offset):
    idx = np.where(counts >= 0.5 * counts.max())[0]
    g = max(_groups(idx), key=lambda g: counts[g].sum())
    return offset + (g[0] + g[-1]) / 2.0, (g[-1] - g[0] + 1) / 2.0, int(counts.max())


def _groups(idx):
    out = []
    for c in idx:
        if out and c - out[-1][-1] <= 1:
            out[-1].append(int(c))
        else:
            out.append([int(c)])
    return out


def read_guide(image, at, which):
    D = _load("_draux")
    F2 = _load("_fig2")
    dk = D.dark(image)
    fr = D.frame(dk)
    xa, ya = _cal(D, F2, dk, fr)
    m = D.colour_mask(image, GREEN, 60)
    out = []
    for a in at:
        if which == "k0":
            r0, r1 = int(ya.px(-0.3)), int(ya.px(-1.9))
            c0, c1 = int(xa.px(0.8)), int(xa.px(1.5))
            col, half, n = _line(m[r0:r1, c0:c1].sum(axis=0), c0)
            d = half + 2 + 2 * xa.rms_px
            row = 0.5 * (r0 + r1)
            out.append({"x": float(a), "y": xa.val(col), "lo": xa.val(col - d), "hi": xa.val(col + d),
                        "px": [col, row],
                        "note": f"vertical guide at column {col:.1f} px, {2 * half:.0f} px wide, "
                                f"{n} green px in its column; x rms {xa.rms_px:.1f} px"})
        else:
            r0, r1 = int(ya.px(1.5)), int(ya.px(0.5))
            c0, c1 = int(xa.px(0.03)), int(xa.px(0.35))
            row, half, n = _line(m[r0:r1, c0:c1].sum(axis=1), r0)
            d = half + 2 + 2 * ya.rms_px
            col = 0.5 * (c0 + c1)
            lo, hi = sorted([ya.val(row + d), ya.val(row - d)])
            out.append({"x": float(a), "y": ya.val(row), "lo": lo, "hi": hi, "px": [col, row],
                        "px_lo": row - d, "px_hi": row + d,
                        "note": f"horizontal guide at row {row:.1f} px, {2 * half:.0f} px thick, "
                                f"{n} green px in its row; y rms {ya.rms_px:.1f} px"})
    return out
