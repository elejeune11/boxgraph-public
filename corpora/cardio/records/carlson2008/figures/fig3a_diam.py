"""This reading: panel A (large arteriole), diameter, right axis 50 to 130 um.
Fig. 3 (p. 5), one panel: the k-th line from the top in the column at each x.
The panel's box spans exactly the labelled axis ends (x 0 to 200 mmHg; y as below),
so the four spines are the calibration marks; the inward ticks at 50, 100 and 150 mmHg
on the bottom spine are added as further x marks to measure the misfit. Steep runs
(arrows pointing at the curves) are skipped."""
import math

import numpy as np

from boxgraph import digitize as D

Y_RANGE = (50.0, 130.0)
INDEX = 1


def _groups(idx):
    out, cur = [], []
    for i in list(idx) + [None]:
        if cur and (i is None or i != cur[-1] + 1):
            out.append((cur[0], cur[-1]))
            cur = []
        if i is not None:
            cur.append(i)
    return out


def _calibrate(image):
    gray = image.astype(float).mean(axis=2)
    d = gray < D.dark_threshold(gray)
    H, W = d.shape
    rowfrac, colfrac = d.mean(axis=1), d.mean(axis=0)
    rows = [g for g in _groups([r for r in range(H) if rowfrac[r] > 0.45])]
    cols = [g for g in _groups([c for c in range(W) if colfrac[c] > 0.45])]
    if len(rows) < 2 or len(cols) < 2:
        raise D.CalibrationError(f"spines found: {len(rows)} rows, {len(cols)} columns")
    top, bot = rows[0], rows[-1]
    left, right = cols[0], cols[-1]
    xl, xr = (left[0] + left[1]) / 2 + 0.5, (right[0] + right[1]) / 2 + 0.5
    yt, yb = (top[0] + top[1]) / 2 + 0.5, (bot[0] + bot[1]) / 2 + 0.5
    band = d[bot[0] - 25:bot[0] - 4, :]
    ticks = [((a + b) / 2 + 0.5) for a, b in _groups([c for c in range(left[1] + 10, right[0] - 10) if band[:, c].all()])]
    xmarks = [(xl, 0.0), (xr, 200.0)]
    if len(ticks) == 3:
        xmarks += [(t, v) for t, v in zip(ticks, (50.0, 100.0, 150.0))]
    xa = D.Axis("linear", xmarks)
    ya = D.Axis("linear", [(yb, Y_RANGE[0]), (yt, Y_RANGE[1])])
    inner = np.zeros_like(d)
    inner[top[1] + 6:bot[0] - 6, left[1] + 6:right[0] - 6] = d[top[1] + 6:bot[0] - 6, left[1] + 6:right[0] - 6]
    return xa, ya, inner


def read(image, at):
    xa, ya, m = _calibrate(image)
    mis = max(xa.residual_px, ya.residual_px, 0.5)
    upp = abs(ya.b)
    out = []
    for x in at:
        col = int(math.floor(xa.to_pixel(float(x))))
        runs = D._column_center(m, col)
        if not runs:
            out.append({"x": float(x), "y": None, "note": "no line in this column"})
            continue
        thin = float(np.min([r[1] for r in runs]))
        lines = [r for r in runs if r[1] <= 1.5 * thin + 1.5]
        if len(lines) <= INDEX:
            out.append({"x": float(x), "y": None, "note": f"only {len(lines)} lines in this column"})
            continue
        centre, half = lines[INDEX]
        # the slope widens the run in a column: half the run height covers it
        y = ya.to_value(centre)
        h = (half + mis + 2) * upp
        out.append({"x": float(x), "y": y, "lo": y - h, "hi": y + h, "px": [col, centre],
                    "note": f"line {INDEX + 1} from the top of {len(lines)}; run half-height {half:.1f} px"})
    return out
