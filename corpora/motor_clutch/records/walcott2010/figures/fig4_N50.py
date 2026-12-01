# Fig. 4 (main panel), PDF p. 6: steady-state stress fiber probability n_sf^inf against substrate modulus E (kPa)
# for N = 10, 20, 30, 50 (top to bottom where they are apart; labels at the right ends).
# Calibration from the image: x = 0 at the y axis line, then the evenly spaced tick marks standing on the x axis are
# 1, 2, ..., 10 kPa (labels 0, 5, 10 printed under the axis line, 5 and 10 under the 5th and 10th tick); y = 0 at the
# x axis line and the ticks right of the y axis are 0.1, 0.2, ..., 1 (label 1 at the 10th). Both fitted by least
# squares; the misfit is reported.
# The curve is the CURVE-th dark run (from the top) in the column, counted among runs above the axis.
import numpy as np

CURVE = 3          # 0: N = 10, 1: N = 20, 2: N = 30, 3: N = 50
NCURVES = 4
X_STEP, Y_STEP, TICK_W = 1.0, 0.1, 5   # tick spacing in axis units (labels 5 and 10; 1); tick width at most, px


def _runs(v):
    out, start = [], None
    for i, b in enumerate(list(v) + [False]):
        if b and start is None:
            start = i
        elif not b and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def _center(prof, a, b):
    w = 255.0 - prof[a: b + 1]
    return float((np.arange(a, b + 1) * w).sum() / w.sum())


def _calibrate(g):
    dark = g < 110
    H, W = g.shape
    colsum = dark.sum(axis=0)
    c = int(np.argmax(colsum[: W // 3]))
    ycols = [x for x in range(max(c - 20, 0), c + 20) if colsum[x] >= 0.8 * colsum[c]]
    yc0, yc1 = min(ycols), max(ycols)
    rowsum = dark.sum(axis=1)
    r = int(np.argmax(rowsum[H // 2:])) + H // 2
    xrows = [y for y in range(r - 20, min(r + 20, H)) if rowsum[y] >= 0.8 * rowsum[r]]
    xr0, xr1 = min(xrows), max(xrows)
    # x ticks: short vertical stubs standing on the axis, light 6 px further up
    band = dark[xr0 - 12: xr0, :].all(axis=0) & ~dark[xr0 - 40: xr0 - 34, :].any(axis=0)
    xt = [((a + b) / 2.0) for a, b in _runs(band) if b - a + 1 <= TICK_W and a > yc1 + 20]
    # y ticks: stubs right of the y axis
    band = dark[:, yc1 + 1: yc1 + 12].all(axis=1) & ~dark[:, yc1 + 30: yc1 + 36].any(axis=1)
    yt = [((a + b) / 2.0) for a, b in _runs(band) if b - a + 1 <= TICK_W and b < xr0 - 20]
    y_col, x_row = (yc0 + yc1) / 2.0, (xr0 + xr1) / 2.0
    # ticks are evenly spaced from the axis line: number each by its distance in tick spacings (the median gap),
    # and keep those that fall within a tenth of a spacing of a whole number (others are curves crossing the band)
    def number(origin, cands):
        cands = sorted(cands, key=lambda p: abs(p - origin))
        s = float(np.median(np.diff(sorted(cands))))
        s = min(s, float(np.median([abs(p - origin) / max(round(abs(p - origin) / s), 1) for p in cands])))
        out = []
        for p in cands:
            k = abs(p - origin) / s
            if round(k) >= 1 and abs(k - round(k)) < 0.1:
                out.append((p, int(round(k))))
        return out
    xn = number(y_col, xt)
    yn = number(x_row, yt)
    xs = [y_col] + [p for p, _ in xn]
    xv = [0] + [k * X_STEP for _, k in xn]
    ys = [x_row] + [p for p, _ in yn]
    yv = [0.0] + [k * Y_STEP for _, k in yn]
    bx, ax = np.polyfit(xs, xv, 1)
    by, ay = np.polyfit(ys, yv, 1)
    mis_x = float(np.max(np.abs(np.array(xs) - (np.array(xv) - ax) / bx)))
    mis_y = float(np.max(np.abs(np.array(ys) - (np.array(yv) - ay) / by)))
    return (ax, bx, ay, by, max(mis_x, mis_y), max(xv), max(yv), xr0, yc1)


def read(image, at):
    g = image.astype(float).mean(axis=2)
    ax, bx, ay, by, mis, nxt, nyt, x_top, y_right = _calibrate(g)
    out = []
    dark = g < 110
    for xv in at:
        c = int(round((float(xv) - ax) / bx))
        prof = g[:, c - 1: c + 2].mean(axis=1)
        col = dark[:, c - 1: c + 2].all(axis=1)
        col[int(x_top) - 20:] = False   # the axis line and its tick marks
        runs = [(a, b) for a, b in _runs(col) if b - a + 1 >= 6]
        note = (f"{len(runs)} curves apart in this column; axes fitted on ticks to x = {nxt:g} and y = {nyt:.2g}, "
                f"misfit {mis:.1f} px")
        if len(runs) != NCURVES and not (CURVE < len(runs) and len(runs) == NCURVES - 1 and CURVE < NCURVES - 1
                                         and float(xv) >= 0.9):
            out.append({"x": float(xv), "y": None, "note": "curves not apart here: " + note})
            continue
        a, b = runs[CURVE]
        mid = _center(prof, max(a - 2, 0), b + 2)
        # 95%: the line's own half-width over 4 (its centre is found to a quarter of it) plus the misfit
        sig = (b - a + 1) / 8.0 + mis + 1.0
        y = ay + by * mid
        out.append({"x": float(xv), "y": y, "lo": ay + by * (mid + 2 * sig), "hi": ay + by * (mid - 2 * sig),
                    "px": [float(c), mid], "px_lo": mid - 2 * sig, "px_hi": mid + 2 * sig, "note": note})
    return out
