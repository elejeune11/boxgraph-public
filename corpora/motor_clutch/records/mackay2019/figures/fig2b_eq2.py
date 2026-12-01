"""Fig. 2B (p. 5): the solid black line, Nin/A(Nin) with A(Nin) from Eq. 2.

Axes: find_axes locates the axis lines and the ticks. The x ticks are evenly spaced every 10
integrins; the tick under the printed label 50 is the third one found (the axis starts at 25), so
the ticks are matched to 30, 40, ..., 230. The three y ticks are matched to 17000, 12000, 7000 um^-2.
Curve: dark ink (gray < 100) eroded with a 7 x 7 square keeps the thick solid and dotted lines.
In each column the solid line is the dark run that continues, column by column, for 40 columns on
both sides (a dot of the dotted line ends within ~20 columns). Where the dotted line touches the
solid one they merge; the interval then covers the whole merged run.
"""
import math

import numpy as np
from scipy import ndimage
from boxgraph.digitize import Axis, find_axes

Y_LABELS = [7000, 12000, 17000]
ERODE = 7
REACH = 40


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


def _solid(mask, col):
    best, bk = None, -1
    for r in _runs(mask[:, col]):
        k = min(_follow(mask, col, r[0], 1, REACH), _follow(mask, col, r[0], -1, REACH))
        if k > bk:
            best, bk = r, k
    return best, bk


def read(image, at):
    f, xa, ya = _axes(image)
    mx, my = max(xa.residual_px, 0.5), max(ya.residual_px, 0.5)
    mask = _mask(image, f)
    halves = []
    for col in range(int(f.y_axis_col) + 60, mask.shape[1] - 60, 7):
        r, k = _solid(mask, col)
        if r is not None and k >= REACH:
            halves.append(r[1])
    typ = float(np.median(halves)) if halves else 3.0
    out = []
    for x in at:
        pc = xa.to_pixel(float(x))
        col = int(math.floor(pc))
        r, k = _solid(mask, col)
        if r is None or k < REACH:
            out.append({"x": float(x), "y": None, "note": f"no continuous thick line in column {col}"})
            continue
        centre, half = r
        half += (ERODE - 1) / 2
        note = "solid line alone"
        if r[1] > 1.6 * typ:
            note = "solid and dotted lines merged; interval covers the merged run"
        rl, _ = _solid(mask, col - 4)
        rr, _ = _solid(mask, col + 4)
        slope = (rr[0] - rl[0]) / 8 if rl is not None and rr is not None else 0.0
        h = half + 0.5 + abs(slope) * mx + my
        a, b = ya.to_value(centre - h), ya.to_value(centre + h)
        out.append({"x": float(x), "y": ya.to_value(centre), "lo": min(a, b), "hi": max(a, b),
                    "px": [pc, centre], "px_lo": centre - h, "px_hi": centre + h,
                    "note": f"{note}; half-height {half:.1f} px, slope {slope:.2f}"})
    return out
