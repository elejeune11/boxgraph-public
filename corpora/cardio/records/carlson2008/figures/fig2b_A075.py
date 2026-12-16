"""This reading: A = 0.75.
Fig. 2B (p. 4): one constant-activation curve (thin line), A = 0, 0.25, 0.5, 0.75 or 1.
The box spans exactly the labelled axis ends (x 0 to 200 mmHg, y 0.0 to 3.0), so its
spines are calibration marks, with the inward ticks at 50, 100, 150 mmHg and 0.5..2.5 added.
The curves are told apart where they cross the row at perfusion 0.25: from left to right
A = 0 (there merged with the heavy line), 0.25, 0.5, 0.75, 1. From there the chosen curve
is followed column by column; columns where it crosses the heavy line or another curve,
or where its run is thicker than a thin line at its slope, are left unread."""
import math

import numpy as np

from boxgraph import digitize as D

WHICH = 3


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
    rows = _groups([r for r in range(H) if rowfrac[r] > 0.45])
    cols = _groups([c for c in range(W) if colfrac[c] > 0.45])
    if len(rows) < 2 or len(cols) < 2:
        raise D.CalibrationError(f"spines found: {len(rows)} rows, {len(cols)} columns")
    top, bot, left, right = rows[0], rows[-1], cols[0], cols[-1]
    mid = lambda g: (g[0] + g[1]) / 2 + 0.5  # noqa: E731
    band = d[bot[0] - 25:bot[0] - 4, :]
    xt = [mid(g) for g in _groups([c for c in range(left[1] + 10, right[0] - 10) if band[:, c].all()])]
    band = d[:, left[1] + 4:left[1] + 25]
    yt = sorted((mid(g) for g in _groups([r for r in range(top[1] + 10, bot[0] - 10) if band[r, :].all()])), reverse=True)
    xmarks = [(mid(left), 0.0), (mid(right), 200.0)]
    if len(xt) == 3:
        xmarks += list(zip(xt, (50.0, 100.0, 150.0)))
    ymarks = [(mid(bot), 0.0), (mid(top), 3.0)]
    if len(yt) == 5:
        ymarks += list(zip(yt, (0.5, 1.0, 1.5, 2.0, 2.5)))
    xa, ya = D.Axis("linear", xmarks), D.Axis("linear", ymarks)
    inner = np.zeros_like(d)
    inner[top[1] + 30:bot[0] - 30, left[1] + 30:right[0] - 30] = d[top[1] + 30:bot[0] - 30, left[1] + 30:right[0] - 30]
    return xa, ya, inner


def _follow(m, c0, r0, step, c_end, t, k0):
    path, hist, c = {}, [(c0, r0)], c0
    while (c - c_end) * step < 0:
        c += step
        recent = hist[-60:]
        if len(recent) >= 8:
            k, b = np.polyfit([p[0] for p in recent], [p[1] for p in recent], 1)
            pred = k * c + b
        else:
            k = k0
            pred = hist[-1][1] + k * (c - hist[-1][0])
        gap = abs(hist[-1][0] - c)
        expect = t * math.sqrt(1 + k * k)
        reach = 8 + 0.3 * expect + 0.05 * abs(k) * gap
        ok = [r for r in D._column_center(m, c) if abs(r[0] - pred) <= reach + r[1]]
        if len(ok) == 1 and ok[0][1] <= 1.3 * expect + 3:
            path[c] = ok[0]
            hist.append((c, ok[0][0]))
        elif len(ok) == 1 and gap < 3:
            hist.append((c, pred))  # crossing: keep going along the extrapolation
        if gap > 300:
            break
    return path


def read(image, at):
    xa, ya, m = _calibrate(image)
    # the thin line's half thickness, from the A = 1 curve where it crosses perfusion 0.25:
    # a line of half thickness t and slope k has vertical half-run t*sqrt(1+k^2) and
    # horizontal half-run t*sqrt(1+k^2)/|k|
    row = int(round(ya.to_pixel(0.25)))
    low = _groups(list(np.nonzero(m[row])[0]))
    if len(low) != 5:
        return [{"x": float(x), "y": None, "note": f"{len(low)} curves cross perfusion 0.25, expected 5"} for x in at]
    g = low[4]
    w = (g[1] - g[0] + 1) / 2
    hv = min(D._column_center(m, int((g[0] + g[1]) / 2)), key=lambda r: abs(r[0] - row))[1]
    t = hv * w / math.hypot(hv, w)
    # the curves are told apart where they cross perfusion 1.25 (below the labels): from
    # left to right A = 0, 0.25, 0.5, 0.75, the heavy line, A = 1
    row = int(round(ya.to_pixel(1.25)))
    groups = _groups(list(np.nonzero(m[row])[0]))
    if len(groups) != 6:
        return [{"x": float(x), "y": None, "note": f"{len(groups)} lines cross perfusion 1.25, expected 6"} for x in at]
    g = groups[[0, 1, 2, 3, 5][WHICH]]
    c0 = int((g[0] + g[1]) / 2)
    runs = D._column_center(m, c0)
    r0 = min(runs, key=lambda r: abs(r[0] - row))[0]
    # the slope at the seed, from the line's horizontal half-run there (the curves rise
    # to the right, so rows decrease)
    wg = (g[1] - g[0] + 1) / 2
    ratio = max(wg / t, 1.0001)
    k0 = -1.0 / math.sqrt(ratio * ratio - 1)
    path = {c0: (r0, 0.0)}
    path.update(_follow(m, c0, r0, +1, m.shape[1], t, k0))
    path.update(_follow(m, c0, r0, -1, 0, t, k0))
    mis = max(xa.residual_px, ya.residual_px, 0.5)
    out = []
    for x in at:
        col = int(math.floor(xa.to_pixel(float(x))))
        if col not in path or path[col][1] == 0.0:
            out.append({"x": float(x), "y": None, "note": "the curve crosses another line, leaves the plot or is covered here"})
            continue
        centre, half = path[col]
        y = ya.to_value(centre)
        # a steep line: the run spans the line's own height in the column; read its centre
        h = (half + mis + 2) * abs(ya.b)
        out.append({"x": float(x), "y": y, "lo": y - h, "hi": y + h, "px": [col, centre],
                    "note": f"run half-height {half:.1f} px"})
    return out
