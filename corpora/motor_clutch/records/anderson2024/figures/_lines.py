"""Shared reading code for the line panels of Fig. 2B-D (substrate position against time).

Calibration: the two axis lines are the longest grey-dark runs of the crop (the y axis is the
column, the x axis the row with most dark pixels). Tick marks are the dark clusters in a band
just outside each axis line (below the x axis, left of the y axis); their centres are matched
in order to the printed tick labels passed by the caller, and a straight line is fitted for
each axis (the misfit is reported and added to every interval).

Curve finding: every pixel is assigned to the nearest colour of the panel's palette after
allowing for anti-aliasing (the pixel is projected on the segment from white to each colour;
the residual off that segment decides, and the pixel must be at least half-way to the colour).
The chosen colour is followed column by column from the origin, keeping the run nearest the
previous position, so crossings and dash gaps do not make it jump to another curve. At each
requested x the curve's centre row is the median over +-2 columns; where the colour is hidden
(under another curve, or a dash gap), the position is interpolated linearly from the nearest
found columns on both sides (at most 80 px away) and the interval is widened by the change
over the gap. Interval: half the line thickness plus the calibration misfit, at 95%.
"""
import numpy as np

WHITE = 255.0


def _clusters(idx, min_gap=3):
    idx = np.asarray(sorted(idx))
    if idx.size == 0:
        return []
    out, start, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - prev > min_gap:
            out.append((start, prev))
            start = i
        prev = i
    out.append((start, prev))
    return out


def calibrate(img, xlabels, ylabels, band=45):
    img = img.astype(float)
    mx, mn = img.max(2), img.min(2)
    dark = (mx < 110) & (mx - mn < 40)
    H, W = dark.shape
    colsum = dark.sum(0)
    ycols = np.where(colsum >= 0.8 * colsum.max())[0]
    yc = [c for c in _clusters(ycols) if c[0] < W / 2][0]          # y axis line, left half
    rowsum = dark.sum(1)
    xrows = np.where(rowsum >= 0.8 * rowsum.max())[0]
    xr = [r for r in _clusters(xrows) if r[0] > H / 2][-1]          # x axis line, lower half
    # x ticks: below the x axis line
    sub = dark[xr[1] + 3: xr[1] + band, :]
    xt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(0) >= 0.75 * (band - 3))[0])
          if b - a < 40 and a >= yc[0] - 10]   # ticks lie on the axis, not under the y labels
    # y ticks: left of the y axis line (a tick crosses the whole band; label text does not)
    sub = dark[:, max(0, yc[0] - band): yc[0] - 3]
    yt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(1) >= 0.75 * (band - 3))[0]) if b - a < 40]
    if len(xt) != len(xlabels) or len(yt) != len(ylabels):
        raise ValueError(f"tick count: x {len(xt)} for {len(xlabels)} labels, y {len(yt)} for {len(ylabels)} labels")
    fx = np.polyfit(xt, xlabels, 1)
    fy = np.polyfit(yt, ylabels, 1)
    rx = np.abs(np.polyval(fx, xt) - np.array(xlabels)).max()
    ry = np.abs(np.polyval(fy, yt) - np.array(ylabels)).max()
    box = (yc[1] + 1, xr[0] - 1)   # first column right of the y axis, last row above the x axis
    return fx, fy, rx, ry, box


def classify(img, palette, tol=45.0):
    p = img.astype(float)
    names = list(palette)
    res_all, alpha_all = [], []
    for name in names:
        d = np.array(palette[name], float) - WHITE
        alpha = ((p - WHITE) @ d) / (d @ d)
        a = np.clip(alpha, 0, 1.3)
        res = np.linalg.norm(p - (WHITE + a[..., None] * d), axis=2)
        res_all.append(res)
        alpha_all.append(alpha)
    res_all, alpha_all = np.array(res_all), np.array(alpha_all)
    k = res_all.argmin(0)
    ok = (np.take_along_axis(res_all, k[None], 0)[0] < tol) & (np.take_along_axis(alpha_all, k[None], 0)[0] >= 0.5)
    lab = np.where(ok, k, -1)
    return lab, names


def trace(mask, c0, c1, r_start, max_step=6.0):
    """Follow the mask from column c0 to c1, starting near row r_start. Returns {col: (row, thick)}."""
    found = {}
    prev, last_c = float(r_start), c0
    for c in range(c0, c1 + 1):
        rows = np.where(mask[:, c])[0]
        if rows.size == 0:
            continue
        runs = [(a, b) for a, b in _clusters(rows, 1)]
        cen = [((a + b) / 2, b - a + 1) for a, b in runs]
        allow = max_step * (1 + (c - last_c))
        best = min(cen, key=lambda t: abs(t[0] - prev))
        if abs(best[0] - prev) <= allow:
            found[c] = best
            prev, last_c = best[0], c
    return found


def read_curve(img, at, xlabels, ylabels, palette, target, start_y=0.0, others_hide=True, max_step=6.0):
    fx, fy, rx, ry, (cbox, rbox) = calibrate(img, xlabels, ylabels)
    lab, names = classify(img, palette)
    mask = lab == names.index(target)
    mask[rbox - 2:, :] = False        # x axis line
    mask[:, : cbox + 2] = False       # y axis line
    # the dotted zero line (and any other horizontal guide) fills a row across the plot; no curve does
    wide = np.where(mask.sum(1) > 0.3 * mask.shape[1])[0]
    for r in wide:
        mask[max(0, r - 12): r + 13, :] = False
    # pixel position of a data x and the data y of a row
    ax, bx = fx                       # data x = ax * col + bx
    ay, by = fy
    col_of = lambda x: (x - bx) / ax  # noqa: E731
    r_start = (start_y - by) / ay
    c_end = img.shape[1] - 1
    found = trace(mask, int(cbox + 3), c_end, r_start, max_step)
    cols = np.array(sorted(found))
    out = []
    for xs in at:
        c = col_of(xs)
        near = [found[k] for k in cols if abs(k - c) <= 2] if cols.size else []
        cal = ry * 1.0
        if len(near) >= 3:
            r = float(np.median([t[0] for t in near]))
            half = float(np.median([t[1] for t in near])) / 2
            y = float(np.polyval(fy, r))
            dy = abs(ay) * half + cal
            out.append({"x": xs, "y": y, "lo": y - dy, "hi": y + dy, "px": [float(c), r],
                        "note": f"line centre over {len(near)} columns, thickness {2*half:.0f} px"})
            continue
        left = cols[cols < c]
        right = cols[cols > c]
        if left.size and right.size and c - left[-1] <= 80 and right[0] - c <= 80:
            cl, cr = left[-1], right[0]
            rl, rr = found[cl][0], found[cr][0]
            r = rl + (rr - rl) * (c - cl) / (cr - cl)
            half = (found[cl][1] + found[cr][1]) / 4
            y = float(np.polyval(fy, r))
            dy = abs(ay) * (half + abs(rr - rl) / 2) + cal
            out.append({"x": xs, "y": y, "lo": y - dy, "hi": y + dy, "px": [float(c), float(r)],
                        "note": f"colour hidden here; interpolated between columns {cl} and {cr}"})
        else:
            out.append({"x": xs, "y": None, "note": "curve not found near this x"})
    return out
