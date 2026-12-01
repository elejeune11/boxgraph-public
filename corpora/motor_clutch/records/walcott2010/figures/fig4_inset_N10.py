# Fig. 4 inset, PDF p. 6: simulated steady-state stress fiber probability against E (Pa), points with +-sd error
# bars, and the interpolation curves labelled N = 10 (upper) and N = 20 (lower).
# Calibration from the image: x = 0 at the y axis line and the tick marks standing on the x axis are 100, 200, 300,
# 400, 500 Pa (label 500 under the last); y = 0 at the x axis line, ticks right of the y axis at 0.5 and 1 (label 1).
# Points: solid discs, found by a morphological opening that removes every line thinner than a disc. Error bars:
# the vertical stem above and below each disc is followed to its cap; the cap's centre row is the bar end.
# SERIES picks the points: "upper" = the higher point at each E (on the N = 10 curve), "lower" = the lower one
# (on the N = 20 curve). Where there is a single point at an E (near E = 0, both curves at 0), it is in both.
import numpy as np
from scipy import ndimage as ndi

SERIES = "upper"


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
    # the inset's frame: full-width dark rows at top and bottom; work inside it
    full = np.where(dark.mean(axis=1) > 0.95)[0]
    top = int(full[full < H // 2].max()) + 1 if (full < H // 2).any() else 0
    bot = int(full[full > H // 2].min()) if (full > H // 2).any() else H
    inner = dark[top:bot]
    colsum = inner.sum(axis=0)
    c = int(np.argmax(colsum[: W // 2]))
    ycols = [x for x in range(c - 15, c + 15) if colsum[x] >= 0.8 * colsum[c]]
    yc0, yc1 = min(ycols), max(ycols)
    rowsum = inner[:, yc1 + 30:].sum(axis=1)
    r = int(np.argmax(rowsum)) + top
    xrows = [y for y in range(r - 15, r + 15) if dark[y, yc1 + 30:].sum() >= 0.8 * dark[r, yc1 + 30:].sum()]
    xr0, xr1 = min(xrows), max(xrows)
    y_col, x_row = (yc0 + yc1) / 2.0, (xr0 + xr1) / 2.0
    band = dark[xr0 - 10: xr0, :].all(axis=0) & ~dark[xr0 - 30: xr0 - 24, :].any(axis=0)
    xt = [(a + b) / 2.0 for a, b in _runs(band) if b - a + 1 <= 3 and a > yc1 + 20]
    band = dark[:, yc1 + 1: yc1 + 10].all(axis=1) & ~dark[:, yc1 + 24: yc1 + 30].any(axis=1)
    yt = [(a + b) / 2.0 for a, b in _runs(band) if b - a + 1 <= 3 and top < a and b < xr0 - 20]

    # ticks evenly spaced from the axis line (x every 100 Pa, y every 0.5): the spacing is the distance from the
    # axis line to the nearest candidate (the first tick); number each candidate by its distance in spacings and
    # drop those off the grid (curves, stems or the arrowhead crossing the tick band)
    def number(origin, cands):
        s = min(abs(p - origin) for p in cands)
        out = []
        for p in sorted(cands, key=lambda q: abs(q - origin)):
            k = abs(p - origin) / s
            if round(k) >= 1 and abs(k - round(k)) < 0.1:
                out.append((p, int(round(k))))
        return out
    xn, yn = number(y_col, xt), number(x_row, yt)
    xs = [y_col] + [p for p, _ in xn]
    xv = [0.0] + [100.0 * k for _, k in xn]
    ys = [x_row] + [p for p, _ in yn]
    yv = [0.0] + [0.5 * k for _, k in yn]
    bx, ax = np.polyfit(xs, xv, 1)
    by, ay = np.polyfit(ys, yv, 1)
    mis = max(float(np.max(np.abs(np.array(xs) - (np.array(xv) - ax) / bx))),
              float(np.max(np.abs(np.array(ys) - (np.array(yv) - ay) / by))) if len(ys) > 2 else 0.0)
    return ax, bx, ay, by, mis, top, bot, max(xv), max(yv), xr0


def _stem_end(dark, cx, start, step, stop):
    """Follow the stem from row `start` in direction `step`; return the row of the cap centre or None."""
    r = start
    n = 0
    while 0 < r < dark.shape[0] - 1 and r != stop:
        if not dark[r, cx - 1: cx + 2].all():
            break
        r += step
        n += 1
    if n < 4:
        return None
    end = r - step
    # the cap: rows near the end where the dark segment is much wider than the stem
    capr = [y for y in range(end - 14 * step, end + step, step) if dark[y, cx - 15: cx + 16].mean() > 0.8]
    return float(np.mean(capr)) if capr else float(end)


def read(image, at):
    g = image.astype(float).mean(axis=2)
    ax, bx, ay, by, mis, top, bot, xmax, ymax, x_top = _calibrate(g)
    dark = g < 110
    yy, xx = np.mgrid[-10:11, -10:11]
    solid = ndi.binary_opening(dark, structure=(xx ** 2 + yy ** 2) <= 100)
    solid[: top + 2] = False
    solid[bot - 2:] = False
    lab, n = ndi.label(solid)
    pts = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(ys) < 300:
            continue
        h, w = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
        if w > 1.6 * h:      # two discs side by side (near E = 0): split by the columns
            k = int(round(w / h))
            for j in range(k):
                sel = (xs >= xs.min() + j * w / k) & (xs < xs.min() + (j + 1) * w / k)
                pts.append((float(xs[sel].mean()), float(ys[sel].mean()), int(sel.sum()), h))
        else:
            pts.append((float(xs.mean()), float(ys.mean()), len(ys), h))
    pts.sort()
    groups = []
    for p in pts:
        if groups and abs(p[0] - groups[-1][-1][0]) < 12:
            groups[-1].append(p)
        else:
            groups.append([p])
    out = []
    for grp in groups:
        grp.sort(key=lambda p: p[1])            # top first
        p = grp[0] if SERIES == "upper" else grp[-1]
        cx, cy, area, h = p
        rad = h / 2.0
        c = int(round(cx))
        on_axis = abs(cx - (-ax / bx)) < 2 * rad     # a disc on the y axis: the axis line is not a stem
        up = None if on_axis else _stem_end(dark, c, int(cy - rad - 2), -1, top)
        down = None if on_axis else _stem_end(dark, c, int(cy + rad + 2), 1, int(x_top) - 2)
        sig_c = 1.5 + mis                        # a disc centre is found to about a pixel or two
        x = ax + bx * cx
        y = ay + by * cy
        r = {"x": x, "y": y, "lo": ay + by * (cy + 2 * sig_c), "hi": ay + by * (cy - 2 * sig_c), "px": [cx, cy],
             "note": f"disc at column {cx:.0f}; {len(grp)} point(s) at this E; axes fitted on ticks to "
                     f"{xmax:g} Pa and {ymax:g}, misfit {mis:.1f} px"}
        if up is not None:
            r["bar_hi"] = ay + by * up
            r["bar_hi_outer"] = ay + by * (up - 4 - mis)
            if down is not None:
                r["bar_lo"] = ay + by * down
                r["bar_lo_outer"] = ay + by * (down + 4 + mis)
            else:
                # lower end hidden behind the disc or the axis: taken as the mirror of the upper
                r["bar_lo"] = 2 * y - r["bar_hi"]
                r["bar_lo_outer"] = 2 * y - r["bar_hi_outer"]
                r["note"] += "; lower bar end hidden, taken as the mirror of the upper"
            r["px_lo"] = up
            r["px_hi"] = down if down is not None else 2 * cy - up
        else:
            r["note"] += "; no error bar visible outside the disc (at most the disc)"
        out.append(r)
    return out
