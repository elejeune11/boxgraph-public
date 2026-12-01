# Fig. S2A, PDF p. 15: nondimensional steady-state friction force F against nondimensional sliding rate V; numerical
# simulations (black dots, fused into a band for V above about 10) and the linear prediction Eq. S2 (the steep line
# by the y axis).
# Calibration from the image: x = 0 at the y axis line; the tick marks standing on the x axis are every 20 (the
# 5th is labelled 100); y = 0 at the x axis line, y = 5 at the tick crossing the y axis (label 5).
# The dots are read where they are fused into a band clear of the Eq. S2 line (V >= 10): the band's centre in the
# column (+-1 px) is the dots' centre.
import numpy as np


def _runs(v):
    out, start = [], None
    for i, b in enumerate(list(v) + [False]):
        if b and start is None:
            start = i
        elif not b and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def _calibrate(g):
    dark = g < 110
    H, W = g.shape
    rowsum = dark.sum(axis=1)
    r = int(np.argmax(rowsum))
    xrows = [y for y in range(r - 15, min(r + 15, H)) if rowsum[y] >= 0.8 * rowsum[r]]
    xr0, xr1 = min(xrows), max(xrows)
    x_row = (xr0 + xr1) / 2.0
    # y axis: the most-dark vertical column in the left third (the Eq. S2 line beside it is slanted, so no single
    # column of it is long)
    colsum = dark[: xr0 - 5, : W // 3].sum(axis=0)
    c = int(np.argmax(colsum))
    ycols = [x for x in range(c - 15, c + 15) if colsum[x] >= 0.8 * colsum[c]]
    yc0, yc1 = min(ycols), max(ycols)
    y_col = (yc0 + yc1) / 2.0
    # x ticks: stubs standing on the axis, numbered by their distance from the axis in spacings
    band = dark[xr0 - 15: xr0, :].all(axis=0)
    xt = [(a + b) / 2.0 for a, b in _runs(band) if b - a + 1 <= 14 and a > yc1 + 40]
    s = min(p - y_col for p in xt)
    xn = [(p, round((p - y_col) / s)) for p in xt if abs((p - y_col) / s - round((p - y_col) / s)) < 0.05]
    xs = [y_col] + [p for p, _ in xn]
    xv = [0.0] + [20.0 * k for _, k in xn]
    bx, ax = np.polyfit(xs, xv, 1)
    mis = float(np.max(np.abs(np.array(xs) - (np.array(xv) - ax) / bx)))
    # y tick: rows where the dark run leaving the axis to the right reaches far (>= 25 px), in a group <= 12 rows tall
    reach = np.zeros(H, int)
    for y in range(H):
        c = yc1
        while c + 1 < W and dark[y, c + 1]:
            c += 1
        reach[y] = c - yc1
    # a labelled tick has its label left of the axis at the same height; dots touching the axis do not
    groups = [(a, b) for a, b in _runs(reach >= 25) if b - a + 1 <= 12 and b < xr0 - 100
              and dark[a - 30: b + 31, max(yc0 - 150, 0): yc0 - 15].any()]
    a, b = max(groups, key=lambda ab: ab[0])     # the 5 tick
    y5 = (a + b) / 2.0
    by = 5.0 / (y5 - x_row)
    ay = -by * x_row
    return ax, bx, ay, by, mis, xr0, yc1, len(xn)


def read(image, at):
    g = image.astype(float).mean(axis=2)
    ax, bx, ay, by, mis, x_top, y_right, nxt = _calibrate(g)
    dark = g < 110
    out = []
    for xv in at:
        c = int(round((float(xv) - ax) / bx))
        col = dark[: int(x_top) - 25, c - 1: c + 2].all(axis=1)
        runs = [(a, b) for a, b in _runs(col) if b - a + 1 >= 15]
        if len(runs) != 1:
            out.append({"x": float(xv), "y": None, "note": f"{len(runs)} dark bands in this column"})
            continue
        a, b = runs[0]
        mid = (a + b) / 2.0
        sig = 2.0 + mis                   # the band edges are sharp; the dots' centres lie on its midline
        out.append({"x": float(xv), "y": ay + by * mid, "lo": ay + by * (mid + 2 * sig),
                    "hi": ay + by * (mid - 2 * sig), "px": [float(c), mid], "px_lo": mid - 2 * sig,
                    "px_hi": mid + 2 * sig,
                    "note": f"dot band rows {a}-{b}; x fitted on {nxt} ticks, misfit {mis:.1f} px; y from the 5 tick"})
    return out
