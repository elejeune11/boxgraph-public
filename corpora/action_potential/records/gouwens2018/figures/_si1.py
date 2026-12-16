"""Supplementary Fig. 1b, c (page 21): horizontal histograms of the estimated Cm of aspiny cells, one
panel each, with the median as a solid coloured line (green in b, blue in c) and Cm = 1 as a dashed
grey line. The figure is an embedded bitmap (slightly blurred); it has tick labels but no tick marks.

Calibration, from the image only: the y axis line is the column with most dark ink, the x axis line
the row with most dark ink right of it. Cm (vertical): the centres of the labels 6, 4, 2, 0 (dark glyph
groups left of the y axis), straight line, largest misfit added. Counts (horizontal): the centres of
the labels below the x axis (0, 10, 20 or 0, 5, 10, 15); a second calibration takes the y axis line as
0; the value is the mean of the two and the interval covers both.

which = "median": the rows where the saturated line colour (max - min channel > 50, max < 210) spans
more than half the plot width; the value is their centre, the interval their extent plus the misfit.
which = "bars": the pale bar colour (max - min > 10, max > 150, not the line) in each row, contiguous from
the y axis; its right end gives the bar length. Bin edges are the rows where the length jumps (by more than 15 px; the bitmap's edges are jagged by a
few px), fitted to a
regular lattice (jumps within 8 rows merged, as the blur spreads an edge; the width by a comb search,
the largest width that fits the most jumps within 7 rows; rows of the median and dashed lines are
skipped); each bin is read as the median length
over its middle half, reported at its centre (Cm), in cells. A bin with no bar reads 0."""
import numpy as np


def groups(idx, gap):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def read(image, at, xlabels, which):
    rgb = image[..., :3].astype(int)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    dark = mx < 110
    H, W = dark.shape
    cs = dark.sum(axis=0)
    yax = int(cs.argmax())
    ycols = [c for c in np.nonzero(cs > 0.7 * cs.max())[0] if abs(c - yax) < 20]
    y_l, y_r = min(ycols), max(ycols)
    rs = dark[:, y_r + 5:].sum(axis=1)
    arows = [r for r in np.nonzero(rs > 0.7 * rs.max())[0] if abs(r - rs.argmax()) < 20]
    a_top, a_bot = min(arows), max(arows)
    # y labels
    reg = dark[:a_bot + 60, max(y_l - 160, 0):y_l - 15]
    ylab = [(g[0] + g[-1]) / 2.0 for g in groups(np.nonzero(reg.any(axis=1))[0], 10) if g[-1] - g[0] > 25]
    if len(ylab) != 4:
        raise ValueError(f"found {len(ylab)} y labels")
    fy = np.polyfit(ylab, [6.0, 4.0, 2.0, 0.0], 1)
    ymis = float(np.max(np.abs(np.polyval(fy, ylab) - [6, 4, 2, 0])))
    # x labels: first text block below the axis
    tr = [g for g in groups(np.nonzero(dark[a_bot + 10:, y_l - 60:].any(axis=1))[0], 2) if g[-1] - g[0] > 20]
    r0, r1 = tr[0][0] + a_bot + 10, tr[0][-1] + a_bot + 11
    cols = np.nonzero(dark[r0:r1, y_l - 60:].any(axis=0))[0] + y_l - 60
    xlab = [(g[0] + g[-1]) / 2.0 for g in groups(cols, 45)]
    xv = [float(v) for v in xlabels]
    if len(xlab) != len(xv):
        raise ValueError(f"found {len(xlab)} x labels, expected {len(xv)}")
    fa = np.polyfit(xlab, xv, 1)
    fb = np.polyfit([(y_l + y_r) / 2.0] + xlab[1:], xv, 1)
    xmis = float(np.max(np.abs(np.polyval(fa, xlab) - xv)))
    line = ((mx - mn) > 50) & (mx < 210)
    pale = ((mx - mn) > 10) & (mx > 150) & ~line
    plot_w = W - y_r
    lrows = np.nonzero(line[:, y_r + 3:].sum(axis=1) > 0.5 * plot_w)[0]
    if which == "median":
        if len(lrows) == 0:
            return [{"x": float(at[0]) if at else 1.0, "y": None, "note": "median line not found"}]
        g = max(groups(lrows, 2), key=len)
        s, e = g[0], g[-1]
        row = (s + e) / 2.0
        v = float(np.polyval(fy, row))
        lo = float(np.polyval(fy, e + 1)) - ymis
        hi = float(np.polyval(fy, s - 1)) + ymis
        x = float(at[0]) if at else 1.0
        return [{"x": x, "y": v, "lo": lo, "hi": hi, "px": [W * 0.7, row], "px_lo": s - 1, "px_hi": e + 1,
                 "note": f"median line rows {s}-{e}; y misfit {ymis:.3f}"}]
    # bars
    grey_dash = (mx - mn < 15) & (mx < 190) & (mx > 90)
    skip = set()
    for g in groups(lrows, 2):
        skip.update(range(g[0] - 8, g[-1] + 9))  # the blur spreads a line over about 8 more rows
    drow = np.nonzero(grey_dash[:, y_r + 3:].sum(axis=1) > 0.3 * plot_w)[0]
    for g in groups(drow, 2):
        skip.update(range(g[0] - 8, g[-1] + 9))
    prof = np.zeros(H)
    for r in range(0, a_top - 2):
        m = pale[r, y_r + 1:] | line[r, y_r + 1:] | grey_dash[r, y_r + 1:]
        if not pale[r, y_r + 1:y_r + 6].any() and not (r in skip and m[:5].any()):
            continue
        idx = np.nonzero(m)[0]
        run = groups(idx, 3)[0]
        prof[r] = run[-1] + 1 if run[0] < 6 else 0
    rows = [r for r in range(H) if prof[r] > 0 and r not in skip]
    first, last = min(rows), max(rows)
    jumps = [r - 0.5 for r in range(first + 1, last + 1)
             if r not in skip and r - 1 not in skip and abs(prof[r] - prof[r - 1]) > 15]
    # the bitmap is blurred: a jump spreads over a few rows; merge jumps closer than 8 rows
    merged = [float(np.mean(g)) for g in groups(sorted(int(j + 0.5) for j in jumps), 8)]
    e = np.array(sorted([m - 0.5 for m in merged]), float)
    # bin width: a comb search. For each trial width (40-140 rows) and phase, count the jumps within
    # 7 rows of a lattice line; the largest width that fits as many jumps as any width is taken (half
    # the true width fits the same jumps, twice it fits fewer)
    best = (-1, 0.0, 0.0)
    for wt in np.arange(40.0, 140.0, 0.5):
        ph = np.mod(e, wt)
        for p0 in np.arange(0.0, wt, 1.0):
            dist = np.abs(((ph - p0) + wt / 2) % wt - wt / 2)
            n = int(np.sum(dist <= 7))
            if n > best[0] or (n == best[0] and wt > best[1]):
                best = (n, wt, p0)
    w = best[1]
    e = e[np.abs(((np.mod(e, w) - best[2]) + w / 2) % w - w / 2) <= 7]
    for _ in range(2):
        k = np.round((e - e[0]) / w)
        A = np.vstack([np.ones_like(k), k]).T
        e0, w = np.linalg.lstsq(A, e, rcond=None)[0]
        e = e[np.abs(A @ np.array([e0, w]) - e) <= 5]
    # extend the lattice to cover every row with a bar
    if w < 20:
        raise ValueError(f"bin width {w:.1f} rows is not plausible")
    while e0 - w > first - 0.5 - w / 2:
        e0 -= w
    nb = int(round((last + 0.5 - e0) / w))
    out = []
    for kk in range(nb):
        ra, rb = int(np.ceil(e0 + (kk + 0.25) * w)), int(np.floor(e0 + (kk + 0.75) * w))
        vals = [prof[r] for r in range(ra, rb + 1) if r not in skip]
        if not vals:  # the middle half lies under a line: use the rest of the bin, 4 rows from its edges
            vals = [prof[r] for r in range(int(e0 + kk * w) + 4, int(e0 + (kk + 1) * w) - 3) if r not in skip]
        cc = e0 + (kk + 0.5) * w
        cm = float(np.polyval(fy, cc))
        if not vals:
            out.append({"x": cm, "y": None, "note": "bin covered by a line"})
            continue
        L = float(np.median(vals))
        if L == 0:
            out.append({"x": cm, "y": 0.0, "lo": 0.0, "hi": 0.3, "px": [y_r + 2, cc], "note": "no bar"})
            continue
        end = y_r + 1 + L
        va, vb = float(np.polyval(fa, end)), float(np.polyval(fb, end))
        v = (va + vb) / 2.0
        dd = 3 * abs(fa[0]) + xmis + abs(va - vb) / 2.0
        out.append({"x": cm, "y": v, "lo": v - dd, "hi": v + dd, "px": [end, cc],
                    "note": f"bin {kk + 1} rows {e0 + kk * w:.0f}-{e0 + (kk + 1) * w:.0f} (width {w * abs(fy[0]):.3f} uF/cm2)"})
    # report from low Cm to high Cm
    return sorted(out, key=lambda r: r["x"])
