# Fig. S2B, PDF p. 15: nondimensional friction force F against nondimensional sliding rate V for V <= 5; numerical
# simulations (black dots, fused into a thick band) and the straight line of the linear prediction Eq. S2.
# Calibration from the image: x = 0 at the y axis line; the tick marks standing on the x axis are every 0.5 (the
# 10th is labelled 5); y = 0 at the x axis line, the stubs right of the y axis every 5 (labels 10 and 20 at the 2nd
# and 4th). Ticks are numbered by their distance from the axis in spacings; the misfit is reported.
# In each column (+-1 px), below the zoomed inset (top left), the dark runs are the Eq. S2 line (upper, thin) and the
# dot band (lower, thick); WHAT picks one. The thin frame of the small shaded box and the gray connector lines are
# not dark enough or not thick enough to count.
import numpy as np

WHAT = "line"     # line | dots


def _runs(v):
    out, start = [], None
    for i, b in enumerate(list(v) + [False]):
        if b and start is None:
            start = i
        elif not b and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def _number(origin, cands, step):
    s = min(abs(p - origin) for p in cands)
    out = []
    for p in cands:
        k = abs(p - origin) / s
        if round(k) >= 1 and abs(k - round(k)) < 0.05:
            out.append((p, step * round(k)))
    return out


def _calibrate(g):
    dark = g < 110
    H, W = g.shape
    rowsum = dark.sum(axis=1)
    r = int(np.argmax(rowsum))
    xrows = [y for y in range(r - 15, min(r + 15, H)) if rowsum[y] >= 0.8 * rowsum[r]]
    xr0, xr1 = min(xrows), max(xrows)
    colsum = dark[: xr0 - 5, : W // 3].sum(axis=0)
    c = int(np.argmax(colsum))
    ycols = [x for x in range(c - 15, c + 15) if colsum[x] >= 0.8 * colsum[c]]
    yc0, yc1 = min(ycols), max(ycols)
    y_col, x_row = (yc0 + yc1) / 2.0, (xr0 + xr1) / 2.0
    band = dark[xr0 - 12: xr0, :].all(axis=0) & ~dark[xr0 - 40: xr0 - 34, :].any(axis=0)
    xt = [(a + b) / 2.0 for a, b in _runs(band) if b - a + 1 <= 12 and a > yc1 + 20]
    band = dark[:, yc1 + 1: yc1 + 12].all(axis=1) & ~dark[:, yc1 + 34: yc1 + 40].any(axis=1)
    yt = [(a + b) / 2.0 for a, b in _runs(band) if b - a + 1 <= 12 and b < xr0 - 20]
    xn, yn = _number(y_col, xt, 0.5), _number(x_row, yt, 5.0)
    xs, xv = [y_col] + [p for p, _ in xn], [0.0] + [v for _, v in xn]
    ys, yv = [x_row] + [p for p, _ in yn], [0.0] + [v for _, v in yn]
    bx, ax = np.polyfit(xs, xv, 1)
    by, ay = np.polyfit(ys, yv, 1)
    mis = max(float(np.max(np.abs(np.array(xs) - (np.array(xv) - ax) / bx))),
              float(np.max(np.abs(np.array(ys) - (np.array(yv) - ay) / by))))
    # the zoomed inset: the lowest long horizontal dark run in the top half is its bottom edge
    inset_bottom, inset_cols = 0, (0, 0)
    for y in range(H // 2):
        for a, b in _runs(dark[y]):
            if b - a + 1 > 400 and a > yc1 + 20:
                inset_bottom, inset_cols = y, (a, b)
    return ax, bx, ay, by, mis, xr0, max(xv), max(yv), inset_bottom, inset_cols


def read(image, at):
    g = image.astype(float).mean(axis=2)
    ax, bx, ay, by, mis, x_top, xmax, ymax, ib, icols = _calibrate(g)
    dark = g < 110
    out = []
    for xv in at:
        c = int(round((float(xv) - ax) / bx))
        col = dark[:, c - 1: c + 2].all(axis=1)
        col[int(x_top) - 15:] = False
        if icols[0] - 5 <= c <= icols[1] + 5:
            col[: ib + 6] = False
        runs = [(a, b) for a, b in _runs(col) if b - a + 1 >= 8]
        if len(runs) != 2:
            out.append({"x": float(xv), "y": None, "note": f"{len(runs)} dark runs here, not the line and the dots"})
            continue
        a, b = runs[0] if WHAT == "line" else runs[1]
        mid = (a + b) / 2.0
        sig = 2.0 + mis
        out.append({"x": float(xv), "y": ay + by * mid, "lo": ay + by * (mid + 2 * sig),
                    "hi": ay + by * (mid - 2 * sig), "px": [float(c), mid], "px_lo": mid - 2 * sig,
                    "px_hi": mid + 2 * sig,
                    "note": f"{WHAT} rows {a}-{b}; axes fitted on ticks to V = {xmax:g} and F = {ymax:g}, "
                            f"misfit {mis:.1f} px"})
    return out
