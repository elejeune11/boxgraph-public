# Fig. 4 (p. 88): crab axon delayed potassium currents (nA) vs. time (ms) for four voltage steps (73, 62,
# 52 and 39 mV, labelled at the right of each trace), measured points with fourth-power fits drawn through.
# TRACE selects the trace by its order from the top (0: 73 mV, 1: 62 mV, 2: 52 mV, 3: 39 mV); the drawn
# curves never cross, so the order holds at every time.
#
# Calibration, from the image: the x axis is the longest dark row in the lower half, the I_K axis the
# longest dark column. The labelled time ticks are the long marks standing on the x axis (1.6, 3.2, 4.8,
# 6.4, 8.0 ms from the left; the minor ticks between are shorter); the labelled current ticks are the long
# marks pointing right from the I_K axis (50, ..., 250 nA from the bottom; the x axis is 0 nA). Both fitted by least
# squares; the misfit enters each interval.
#
# Points: the measurements were sampled at the same times on all four traces, so they stand in columns.
# Filled symbols (73, 52, 39 mV) survive a morphological opening wider than the drawn lines; the crosses of
# 62 mV survive as smaller blobs where they stand clear of their line and as larger ones where they sit on
# it. Sample columns are where blobs of a symbol's size repeat; at each column the blobs within it are the
# candidates (blobs closer than 40 px in one column are one symbol split by the opening). They are
# assigned to the four traces in their top-to-bottom order. Where there are fewer candidates than traces
# (the first samples, where the lower traces are still at zero and hidden in the axis), the missing ones
# are the lowest. Where there are more (a letter of a step label beside the last points), the
# order-preserving subset nearest the previous column's rows is kept. The step labels ("73mV", ...)
# stand between the last two sample columns; the axis title I_K stands above 240 nA. The points at t = 0
# (on the origin) and the hidden ones near zero are not read.
import numpy as np
from scipy import ndimage

TRACE = 3


def _runs(m):
    m = np.concatenate([[False], np.asarray(m, bool), [False]])
    d = np.diff(m.astype(int))
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0] - 1))


def _longest(m):
    r = _runs(m)
    if not r:
        return 0, (0, 0)
    a, b = max(r, key=lambda t: t[1] - t[0])
    return b - a + 1, (a, b)


def _disk(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return yy ** 2 + xx ** 2 <= r * r


def _group(v, gap):
    out, cur = [], []
    for c in sorted(v) + [None]:
        if cur and (c is None or c > cur[-1] + gap):
            out.append(cur)
            cur = []
        if c is not None:
            cur.append(c)
    return out


def _regular(cands, tol=0.06):
    """The largest evenly spaced subset of candidate positions, allowing the scan's uneven spacing (a share
    `tol` of the step); ties go to the wider spacing."""
    c = sorted(cands)
    best = []
    for i in range(len(c)):
        for j in range(i + 1, len(c)):
            step = c[j] - c[i]
            members = [c[i], c[j]]
            while True:
                target = members[-1] + (members[-1] - members[0]) / (len(members) - 1)
                near = [x for x in c if abs(x - target) <= tol * step]
                if not near:
                    break
                members.append(min(near, key=lambda x: abs(x - target)))
            if len(members) > len(best) or (len(members) == len(best) and members[1] - members[0] > best[1] - best[0]):
                best = members
    return best


def _lsq(px, vals):
    px, vals = np.asarray(px, float), np.asarray(vals, float)
    b, a = np.polyfit(vals, px, 1)  # pixel = a + b * value
    return a, b, float(np.sqrt(np.mean((px - (a + b * vals)) ** 2)))


def calibrate(dark):
    H, W = dark.shape
    xr = max(range(H // 2, H), key=lambda r: _longest(dark[r, :])[0])
    _, (xc0, xc1) = _longest(dark[xr, :])
    rows = [r for r in range(xr - 30, xr + 30) if _longest(dark[r, xc0:xc1])[0] > 0.8 * (xc1 - xc0)]
    xtop, xbot = min(rows), max(rows)
    yc = max(range(W // 3), key=lambda c: _longest(dark[:xtop, c])[0])
    _, (yr0, _) = _longest(dark[:xtop, yc])
    cols = [c for c in range(max(yc - 30, 0), yc + 30) if _longest(dark[yr0:xtop, c])[0] > 0.5 * (xtop - yr0)]
    yleft, yright = min(cols), max(cols)
    # long time ticks: dark over a tall band standing on the axis
    band = dark[xtop - 45:xtop - 5, :].all(axis=0)
    band[:yright + 100] = False
    xt = _regular([0.5 * (g[0] + g[-1]) for g in _group(np.where(band)[0], 3) if g[-1] - g[0] < 30])
    xv = [1.6 * (k + 1) for k in range(len(xt))]
    # labelled current ticks: marks pointing right from the axis, ending well before any curve would
    ys = []
    for r in range(yr0, xtop - 60):
        n, (p, q) = _longest(dark[r, yright + 1:yright + 160])
        if p <= 3 and 35 <= n <= 90:
            ys.append(r)
    yt = _regular([0.5 * (g[0] + g[-1]) for g in _group(ys, 3) if g[-1] - g[0] < 30])
    x0 = 0.5 * (xtop + xbot)
    step = np.median(np.diff(sorted(yt)))
    yt = yt + [x0]  # the x axis is 0 nA
    yv = [50.0 * round((x0 - r) / step) for r in yt]
    xa, xb, xrms = _lsq(xt, xv)
    ya, yb, yrms = _lsq(yt, yv)
    return dict(xa=xa, xb=xb, xrms=xrms, nx=len(xt), ya=ya, yb=yb, yrms=yrms, ny=len(yt),
                box=(yright, yr0, xc1, xtop), xt=list(zip(xt, xv)), yt=list(zip(yt, yv)))


def candidates(dark, cal):
    c0, r0, c1, r1 = cal["box"]
    op = ndimage.binary_opening(dark, structure=_disk(8))
    lab, n = ndimage.label(op)
    blobs = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        a = int((lab[sl] == i).sum())
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        cy, cx = ndimage.center_of_mass(lab[sl] == i)
        cy += sl[0].start
        cx += sl[1].start
        if a < 350 or max(h, w) > 120 or cx < c0 + 60 or cy > r1 - 20 or cy < r0:
            continue
        blobs.append((cx, cy, a))
    # sample columns: columns where symbol-sized blobs (area >= 900) repeat
    big = [b for b in blobs if b[2] >= 900]
    cols = []
    for g in _group([b[0] for b in big], 30):
        if len(g) >= 2:
            cols.append(float(np.median(g)))
    # the step labels stand just left of the last column: a column closer to the last one than three
    # quarters of the mean column spacing is text, not a sample time
    cols = sorted(cols)
    t = lambda c: (c - cal["xa"]) / cal["xb"]  # noqa: E731
    mean_gap = (t(cols[-1]) - t(cols[0])) / len(cols)
    out = [c for c in cols if c == cols[-1] or t(cols[-1]) - t(c) >= 0.75 * mean_gap]
    # the axis title I_K stands at the top left, above 240 nA, where nothing is plotted
    top = cal["ya"] + cal["yb"] * 240.0
    res = {}
    for c in out:
        bs = sorted([b for b in blobs if abs(b[0] - c) < 30 and b[1] > top], key=lambda b: b[1])
        # one symbol split in two by the opening: blobs closer than 40 px in a column are one symbol
        merged = []
        for b in bs:
            if merged and b[1] - merged[-1][1] < 40:
                if b[2] > merged[-1][2]:
                    merged[-1] = b
                continue
            merged.append(b)
        res[c] = merged
    return res


def assign(cands, ntr=4):
    """Traces in their top-to-bottom order. With fewer candidates than traces the missing ones are the
    lowest (the traces converge at zero near the start); with more (a letter of a step label in the last
    column) keep the order-preserving subset nearest the rows of the neighbouring column."""
    from itertools import combinations
    cols = sorted(cands)
    out = {k: {} for k in range(ntr)}
    last = None
    for c in cols:
        bs = cands[c]
        if len(bs) > ntr and last is not None:
            bs = min(combinations(bs, ntr), key=lambda sub: sum(abs(b[1] - last[k]) for k, b in enumerate(sub)))
        elif len(bs) > ntr:
            continue
        for k, b in enumerate(bs):
            out[k][c] = b
        if len(bs) == ntr:
            last = [b[1] for b in bs]
    return out


def read(image, at):
    img = np.asarray(image)
    gray = img[..., :3].mean(axis=2) if img.ndim == 3 else img.astype(float)
    dark = gray < 128
    cal = calibrate(dark)
    cands = candidates(dark, cal)
    tr = assign(cands)
    res = []
    e_cal = np.hypot(cal["xrms"], cal["yrms"])
    for c, (cx, cy, a) in sorted(tr[TRACE].items()):
        x = (cx - cal["xa"]) / cal["xb"]
        y = (cy - cal["ya"]) / cal["yb"]
        n = len(cands[c])
        e_px = 2 * np.sqrt(6.0 ** 2 + e_cal ** 2 + (10.0 if a >= 1500 else 0.0) ** 2)
        e = abs(e_px / cal["yb"])
        res.append({"x": float(x), "y": float(y), "lo": float(y - e), "hi": float(y + e),
                    "px": [float(cx), float(cy)], "px_lo": float(cy + e_px), "px_hi": float(cy - e_px),
                    "note": f"{n} candidates in this column; x fit {cal['nx']} ticks rms {cal['xrms']:.1f} px, "
                            f"y fit {cal['ny']} ticks rms {cal['yrms']:.1f} px"})
    return res
