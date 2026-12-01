# Fig. 3D (top), PDF p. 4: time course of n_sf for N = 7 at three turnover rates; thin horizontal lines mark the
# steady-state values n_sf^inf (label at the right). From the top: k_to tau = 0 (at 1.0), 0.003, 0.03 (near 0).
# Calibration from the image: y = 0 at the x axis line, y = 0.5 at the tick right of the y axis, checked against the
# centre of the "1.0" label; x = 0 at the y axis line, the ticks standing on the x axis at 150 and 300 (label 300).
# A thin line is a dark run at most 8 px tall, with light pixels just above and below, that continues horizontally
# for at least 200 px (marker outlines and the thick fitted curves do not). LINE picks it by order from the top.
import numpy as np

LINE = 0      # 0: k_to tau = 0, 1: 0.003, 2: 0.03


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
    colsum = dark[:, : W // 3].sum(axis=0)
    c = int(np.argmax(colsum))
    ycols = [x for x in range(c - 15, c + 15) if colsum[x] >= 0.8 * colsum[c]]
    yc0, yc1 = min(ycols), max(ycols)
    # x axis: the row in the lower half with the longest unbroken dark run (gray markers sitting on the axis count
    # as dark, so the axis is not broken by them; rows of markers elsewhere are broken by white gaps)
    dk = g < 140
    longest = np.array([max([b - a + 1 for a, b in _runs(dk[y])] or [0]) for y in range(H)])
    longest[: H // 2] = 0
    r = int(np.argmax(longest))
    xrows = [y for y in range(r - 15, min(r + 15, H)) if longest[y] >= 0.8 * longest[r]]
    xr0, xr1 = min(xrows), max(xrows)
    y_col, x_row = (yc0 + yc1) / 2.0, (xr0 + xr1) / 2.0
    # y tick at 0.5: a stub right of the axis with light pixels further right and above/below
    band = (g[:, yc1 + 1: yc1 + 10] < 160).all(axis=1) & (g[:, yc1 + 25: yc1 + 35] > 200).all(axis=1)
    yt = [(a + b) / 2.0 for a, b in _runs(band) if b - a + 1 <= 6 and b < xr0 - 100]
    # the tick nearest half-way between the axis and the "1.0" label
    # (the panel letter "D" at the very top is left out)
    labr = [ab for ab in _runs((g[:, : yc0 - 20] < 100).any(axis=1))
            if ab[1] < xr0 - 100 and ab[0] > 0.06 * H and ab[1] - ab[0] > 0.035 * H]   # digit-tall groups only
    y1 = (labr[0][0] + labr[0][1]) / 2.0
    y05 = min(yt, key=lambda p: abs(p - (x_row + y1) / 2.0))
    by = 0.5 / (y05 - x_row)
    ay = -by * x_row
    mis = abs((ay + by * y1) - 1.0) / abs(by)
    # x: the tick marks are hidden under markers, so x = 300 is taken at the centre of the "300" label (the widest
    # label group under the axis); x matters little here, the lines being horizontal
    lab = (g[xr1 + 60: xr1 + 60 + int(0.07 * H)] < 100).any(axis=0)   # below the markers sitting on the axis
    cols = np.where(lab)[0]
    groups = []
    for p in cols:
        if groups and p - groups[-1][1] < 40:
            groups[-1][1] = p
        else:
            groups.append([p, p])
    a, b = max(groups, key=lambda ab: ab[1] - ab[0])
    bx = 300.0 / ((a + b) / 2.0 - y_col)
    ax = -bx * y_col
    return ax, bx, ay, by, mis, xr0


def read(image, at):
    g = image.astype(float).mean(axis=2)
    ax, bx, ay, by, mis, x_top = _calibrate(g)
    dark = g < 110
    out = []
    for xv in at:
        c = int(round((float(xv) - ax) / bx))
        lines = []
        for a, b in _runs(dark[: int(x_top) - 10, c]):
            if b - a + 1 > 8 or a < 8:
                continue
            if g[a - 6, c] < 200 or g[b + 6, c] < 200:
                continue
            row = (a + b) // 2
            left = right = c
            while left > 0 and dark[row, left - 1]:
                left -= 1
            while right < g.shape[1] - 1 and dark[row, right + 1]:
                right += 1
            if right - left >= 200:
                w = 255.0 - g[a - 3: b + 4, c]
                lines.append(float((np.arange(a - 3, b + 4) * w).sum() / w.sum()))
        if len(lines) <= LINE:
            out.append({"x": float(xv), "y": None, "note": f"{len(lines)} thin lines clear in this column"})
            continue
        mid = lines[LINE]
        sig = 1.5 + mis
        out.append({"x": float(xv), "y": ay + by * mid, "lo": ay + by * (mid + 2 * sig),
                    "hi": ay + by * (mid - 2 * sig), "px": [float(c), mid], "px_lo": mid - 2 * sig,
                    "px_hi": mid + 2 * sig,
                    "note": f"{len(lines)} thin lines clear in this column; y misfit at the 1.0 label {mis:.1f} px"})
    return out
