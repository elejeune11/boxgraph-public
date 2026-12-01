"""Fig. 2B (p. 5): the dotted black line, Nin/A(Nin) from the MAP estimate of A(Nin).

Axes as in fig2b_eq2: x ticks every 10 integrins matched to 30, 40, ..., 230 (the third is under the
label 50), y ticks matched to 17000, 12000, 7000 um^-2.
Dark ink (gray < 100) eroded with a 7 x 7 square keeps only the thick solid and dotted lines.
The solid line is the run that continues for 40 columns on both sides; every other run is a dot.
At each requested Nin the dot centres within +-18 columns are collected (where a dot touches the
solid line the merged run is taken, with its full extent) and a straight line is fitted to them;
the value is the fit at the requested column. The interval covers the dot half-height, the largest
fit residual, the slope times the x misfit, and the y misfit.
"""
import math

import numpy as np
from scipy import ndimage
from boxgraph.digitize import Axis, find_axes

Y_LABELS = [7000, 12000, 17000]
ERODE = 7
REACH = 40
WIN = 18


def _axes(image):
    f = find_axes(image)
    xt = sorted(f.x_ticks)
    if len(xt) < 15 or len(f.y_ticks) != len(Y_LABELS):
        raise ValueError(f"tick count {len(xt)}, {len(f.y_ticks)}")
    xa = Axis("linear", [(p, 30 + 10 * i) for i, p in enumerate(xt)])
    ya = Axis("linear", list(zip(sorted(f.y_ticks, reverse=True), Y_LABELS)))
    return f, xa, ya


def _runs(col):
    idx = np.nonzero(col)[0]
    if idx.size == 0:
        return []
    cuts = np.nonzero(np.diff(idx) > 1)[0]
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]]
    return [((s + e) / 2 + 0.5, (e - s + 1) / 2) for s, e in zip(starts, ends)]


def _follow(mask, col, centre, step, n, tol=9.0, clean=5.5):
    """Columns a run continues; merged runs (eroded half-height > clean) do not move the track,
    which is predicted from the slope of the clean part."""
    hist, k = [(0, centre)], 0
    for i in range(1, n + 1):
        cc = col + step * i
        if not (0 <= cc < mask.shape[1]):
            break
        j = max(0, len(hist) - 10)
        slope = (hist[-1][1] - hist[j][1]) / (hist[-1][0] - hist[j][0]) if len(hist) > 2 else 0.0
        pred = hist[-1][1] + slope * (i - hist[-1][0])
        near = [r for r in _runs(mask[:, cc]) if abs(r[0] - pred) <= tol + r[1]]
        if not near:
            break
        r = min(near, key=lambda r: abs(r[0] - pred))
        if r[1] <= clean:
            hist.append((i, r[0]))
        k = i
    return k


def _mask(image, f):
    gray = image.astype(float).mean(axis=2)
    m = gray < 100
    m[:, : int(f.y_axis_col + 25)] = False
    m[int(f.x_axis_row - 25):, :] = False
    return ndimage.binary_erosion(m, structure=np.ones((ERODE, ERODE), bool))


def _split(mask, col):
    rs = _runs(mask[:, col])
    best, bk = None, -1
    for r in rs:
        k = min(_follow(mask, col, r[0], 1, REACH), _follow(mask, col, r[0], -1, REACH))
        if k > bk:
            best, bk = r, k
    if bk < REACH:
        return None, bk, rs
    return best, bk, [r for r in rs if r is not best]


def read(image, at):
    f, xa, ya = _axes(image)
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    mask = _mask(image, f)
    typ = []
    for col in range(int(f.y_axis_col) + 60, mask.shape[1] - 60, 9):
        s, k, _ = _split(mask, col)
        if s is not None:
            typ.append(s[1])
    typ = float(np.median(typ)) if typ else 3.0
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        pts, merged = [], 0
        for c in range(col - WIN, col + WIN + 1):
            if not (0 <= c < mask.shape[1]):
                continue
            s, k, others = _split(mask, c)
            if others:
                for r in others:
                    pts.append((c, r[0], r[1]))
            elif s is not None and s[1] > 1.6 * typ:
                pts.append((c, s[0], s[1]))
                merged += 1
        if len(pts) < 4:
            out.append({"x": float(x), "y": None, "note": "no dots found near this column"})
            continue
        pts = np.array(pts)
        med = np.median(pts[:, 1])
        pts = pts[np.abs(pts[:, 1] - med) < 40]
        if len(pts) < 4 or np.ptp(pts[:, 0]) < 8:
            out.append({"x": float(x), "y": None, "note": "too few dots near this column"})
            continue
        A = np.c_[pts[:, 0] + 0.5 - pc, np.ones(len(pts))]
        coef, *_ = np.linalg.lstsq(A, pts[:, 1], rcond=None)
        slope, centre = coef
        resid = float(np.max(np.abs(A @ coef - pts[:, 1])))
        half = float(np.max(pts[:, 2])) + (ERODE - 1) / 2
        h = half + resid + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        note = f"{len(pts)} dot columns, fit residual {resid:.1f} px"
        if merged:
            note += f"; {merged} columns where a dot merges with the solid line"
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h, "note": note})
    return out
