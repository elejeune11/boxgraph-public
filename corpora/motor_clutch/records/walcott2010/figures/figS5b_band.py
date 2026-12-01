# Fig. S5B, PDF p. 17: sliding rate of the loaded filament, v in units of L/tau, against t/tau, four turnover traces
# and a dashed horizontal line (the constant zeta0 the SI takes, "0.06 (Dashed Line)").
# Calibration from the image: x = 0 at the y axis line, the tick marks on the x axis are 150, 300, 450
# (label 300 under the second; the marks stand on the axis line); y = 0 at the x axis line, y = 0.1 at the tick right of the y axis (label 0.1).
# WHAT = "dashed": the dashed line, read right of the traces' end where it is alone. The line is horizontal, so
#   each reading takes the nearest dash within one dash period of the asked x.
# WHAT = "band": the four turnover traces together (they overlap and cannot be told apart): the median row of all
#   trace crossings (runs of trace pixels) in the column (+-1 px), the dashed line's rows left out; lo and hi are
#   the lowest and highest trace.
import numpy as np

WHAT = "band"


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
    dark = g < 80
    H, W = g.shape
    colsum = dark.sum(axis=0)
    c = int(np.argmax(colsum[: W // 3]))
    ycols = [x for x in range(c - 15, c + 15) if colsum[x] >= 0.8 * colsum[c]]
    yc0, yc1 = min(ycols), max(ycols)
    rowsum = dark.sum(axis=1)
    r = int(np.argmax(rowsum))
    xrows = [y for y in range(r - 15, min(r + 15, H)) if rowsum[y] >= 0.8 * rowsum[r]]
    xr0, xr1 = min(xrows), max(xrows)
    y_col, x_row = (yc0 + yc1) / 2.0, (xr0 + xr1) / 2.0
    # x ticks: stubs standing on the axis line (no trace comes down to the axis)
    band = dark[xr0 - 15: xr0, :].all(axis=0)
    xt = sorted((a + b) / 2.0 for a, b in _runs(band) if b - a + 1 <= 14 and a > yc1 + 20)
    # y tick: the stub right of the axis, the topmost one
    band = dark[:, yc1 + 1: yc1 + 15].all(axis=1)
    yt = [(a + b) / 2.0 for a, b in _runs(band) if b - a + 1 <= 14 and b < xr0 - 100]
    # number the ticks by their distance from the axis in spacings (the nearest one is the first tick); the
    # arrowhead and anything else off the grid is dropped
    s = min(p - y_col for p in xt)
    xn = [(p, round((p - y_col) / s)) for p in xt if abs((p - y_col) / s - round((p - y_col) / s)) < 0.05]
    xs = [y_col] + [p for p, _ in xn]
    xv = [0.0] + [150.0 * k for _, k in xn]
    xt = [p for p, _ in xn]
    bx, ax = np.polyfit(xs, xv, 1)
    mis = float(np.max(np.abs(np.array(xs) - (np.array(xv) - ax) / bx)))
    # the 0.1 tick: the lowest stub in the top fifth (the arrowhead is above it; the dashed line, which starts
    # at the axis, is far lower)
    y01 = max(p for p in yt if p < 0.2 * x_row)
    by = 0.1 / (y01 - x_row)
    ay = -by * x_row
    return ax, bx, ay, by, mis, xr0, yc1, len(xt)


def _dashed_row(g, ax, bx, x_top):
    """The dashed line's row: the row, right of every trace, with the most black pixels in short runs."""
    W = g.shape[1]
    c_end = int(round((455.0 - ax) / bx))
    region = g[: int(x_top) - 20, c_end: W - 80] < 80
    counts = region.sum(axis=1)
    counts[: g.shape[0] // 4] = 0    # the legend frame (top right) is above the plotted values
    r = int(np.argmax(counts))
    a = b = r
    while a > 0 and counts[a - 1] >= 0.3 * counts[r]:
        a -= 1
    while b < len(counts) - 1 and counts[b + 1] >= 0.3 * counts[r]:
        b += 1
    return (a + b) / 2.0, a, b


def read(image, at):
    g = image.astype(float).mean(axis=2)
    ax, bx, ay, by, mis, x_top, y_right, nxt = _calibrate(g)
    drow, d0, d1 = _dashed_row(g, ax, bx, x_top)
    # the legend's frame: the lowest long horizontal dark run in the top third, and where it starts
    legend_bottom, legend_left = 0, g.shape[1]
    for r in range(g.shape[0] // 3):
        for a, b in _runs(g[r] < 80):
            if b - a + 1 > 300 and a > y_right + 50:
                legend_bottom, legend_left = r, a
    out = []
    for xv in at:
        c = int(round((float(xv) - ax) / bx))
        if WHAT == "dashed":
            period = int(abs(40.0 / bx)) + 1      # search within +-40 in t/tau for a dash
            seg = g[d0 - 3: d1 + 4, c - period: c + period + 1] < 80
            cols = np.where(seg.any(axis=0))[0]
            if len(cols) == 0:
                out.append({"x": float(xv), "y": None, "note": "no dash near this x"})
                continue
            cc = int(cols[np.argmin(np.abs(cols - period))]) + c - period
            col = g[d0 - 6: d1 + 7, cc]
            w = np.clip(255.0 - col, 0, None)
            mid = float((np.arange(d0 - 6, d1 + 7) * w).sum() / w.sum())
            sig = (d1 - d0 + 1) / 4.0 + 1.0 + mis
            out.append({"x": float(xv), "y": ay + by * mid, "lo": ay + by * (mid + 2 * sig),
                        "hi": ay + by * (mid - 2 * sig), "px": [float(cc), mid],
                        "note": f"dash centre at column {cc}; line rows {d0}-{d1}; x axis fitted on {nxt} ticks, "
                                f"misfit {mis:.1f} px; y from the 0.1 tick"})
        else:
            sub = g[: int(x_top) - 60, c - 1: c + 2]     # above the axis line and its tick marks
            trace = (sub < 225).any(axis=1)
            trace[d0 - 4: d1 + 5] = False
            trace[: 40] = False
            # leave out the legend box (top right, above every trace): rows above its bottom edge
            trace[: legend_bottom + 3] = False if c > legend_left - 3 else trace[: legend_bottom + 3]
            rows = np.where(trace)[0]
            if len(rows) == 0:
                out.append({"x": float(xv), "y": None, "note": "no trace pixels in this column"})
                continue
            # one value per trace crossing (a run of trace pixels), so a steep spike counts once, not per pixel
            centres = [(a + b) / 2.0 for a, b in _runs(trace)]
            mid = float(np.median(centres))
            out.append({"x": float(xv), "y": ay + by * mid, "lo": ay + by * float(rows.max()),
                        "hi": ay + by * float(rows.min()), "px": [float(c), mid],
                        "px_lo": float(rows.min()), "px_hi": float(rows.max()),
                        "note": f"{len(centres)} trace crossings in the column; their median; interval = "
                                f"lowest to highest trace; x axis misfit {mis:.1f} px"})
    return out
