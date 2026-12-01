# Fig. 3D (bottom), PDF p. 4: steady-state stress fiber probability n_sf^inf against bundle size N.
# Reads the circle markers of one turnover series, identified by its fill (from the legend):
#   white = kto tau 0, light gray = 0.003, mid gray = 0.03, black = infinity.
# Calibration from the image: x = 0 at the y axis line, x = 5 at the first x tick; y = 0 at the x axis line,
# y = 0.5 at the y tick. Checks: the "20" label centre and the "1.0" label centre.
# Each marker centre is found by a Hough vote for a circle of the marker's fill radius over the boundary of the
# visible fill, so that a marker partly covered by another marker is still centred on its own outline.
import numpy as np
from scipy import ndimage as ndi

SERIES = "white"           # white | light | mid | black
LEVELS = {"light": 184.0, "mid": 119.0}


def _runs(v):
    out, start = [], None
    for i, b in enumerate(list(v) + [False]):
        if b and start is None:
            start = i
        elif not b and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def _axes(g):
    dark = g < 100
    H, W = g.shape
    colsum = dark[:, : W // 3].sum(axis=0)
    ycols = np.where(colsum >= 0.9 * colsum.max())[0]
    yc0, yc1 = ycols.min(), ycols.max()
    rowsum = dark[H // 2:, :].sum(axis=1)
    xrows = np.where(rowsum >= 0.9 * rowsum.max())[0] + H // 2
    xr0, xr1 = xrows.min(), xrows.max()
    # x ticks: short dark stubs above the x axis, light on both sides
    xt = []
    band = dark[xr0 - 15: xr0, :]
    full = band.all(axis=0)
    for a, b in _runs(full):
        if 4 <= b - a + 1 <= 12 and a > yc1 + 10:
            side = g[xr0 - 15: xr0, max(a - 8, 0): a - 2].min() > 200 and g[xr0 - 15: xr0, b + 3: b + 9].min() > 200
            if side:
                xt.append((a + b) / 2.0)
    # y ticks: short dark stubs right of the y axis
    yt = []
    band = g[:, yc1 + 1: yc1 + 11] < 160
    full = band.all(axis=1)
    for a, b in _runs(full):
        if 1 <= b - a + 1 <= 12 and b < xr0 - 10:
            if g[max(a - 8, 0): a - 2, yc1 + 1: yc1 + 11].min() > 200 and g[b + 3: b + 9, yc1 + 1: yc1 + 11].min() > 200:
                w = 255.0 - g[a - 2: b + 3, yc1 + 1: yc1 + 11].mean(axis=1)  # weighted by darkness (antialiased)
                yt.append(float((np.arange(a - 2, b + 3) * w).sum() / w.sum()))
    return (yc0 + yc1) / 2.0, (xr0 + xr1) / 2.0, sorted(xt), sorted(yt), xr0, yc1


def _legend_box(g, x_row, y_col):
    dark = g < 100
    H, W = g.shape
    cols = [c for c in range(int(y_col) + 40, W) if dark[: int(x_row) - 20, c].sum() > 0.25 * H]
    if not cols:
        return None
    groups = _runs(np.isin(np.arange(W), cols))
    c0, c1 = groups[0][0], groups[-1][1]
    rows = np.where(dark[:, c0 + 20: c1 - 20].mean(axis=1) > 0.95)[0]
    rows = rows[rows < x_row - 20]
    return (c0, rows.min(), c1, rows.max())


def _mask(g):
    if SERIES in LEVELS:
        return np.abs(g - LEVELS[SERIES]) < 18
    if SERIES == "black":
        m = g < 70
        yy, xx = np.mgrid[-11:12, -11:12]
        return ndi.binary_opening(m, structure=(xx ** 2 + yy ** 2) <= 121)
    return g > 235


def _hough(by, bx, r, shape):
    """Circles of radius r through the boundary points: each point votes for the centres at distance r.
    Returns (cx, cy, half-spread of the peak in rows, votes) for every separate peak."""
    acc = np.zeros(shape, float)
    ang = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    for a in ang:
        cy = np.rint(by + r * np.sin(a)).astype(int)
        cx = np.rint(bx + r * np.cos(a)).astype(int)
        ok = (cy >= 0) & (cy < shape[0]) & (cx >= 0) & (cx < shape[1])
        np.add.at(acc, (cy[ok], cx[ok]), 1.0 / len(ang))
    acc = ndi.uniform_filter(acc, 3) * 9
    peaks = []
    work = acc.copy()
    while True:
        i = int(np.argmax(work))
        cy, cx = divmod(i, shape[1])
        v = work[cy, cx]
        if (peaks and v < 0.35 * peaks[0][3]) or len(peaks) > 40:
            break
        win = acc[max(cy - 6, 0): cy + 7, max(cx - 6, 0): cx + 7]
        yy, xx = np.where(win >= 0.9 * v)
        spread = (yy.max() - yy.min()) / 2.0 + 1.0
        peaks.append((float(cx), float(cy), float(spread), float(v)))
        yy, xx = np.mgrid[0: shape[0], 0: shape[1]]
        work[(yy - cy) ** 2 + (xx - cx) ** 2 < (0.8 * r) ** 2] = 0
    return peaks


def read(image, at):
    g = image.astype(float).mean(axis=2)
    y_col, x_row, xt, yt, x_top, y_right = _axes(g)
    # x: 0 at the y axis line, 5 at the first tick; y: 0 at the x axis line, 0.5 at the tick
    px_per_x = (xt[0] - y_col) / 5.0
    px_per_y = (x_row - yt[0]) / 0.5
    to_x = lambda c: (c - y_col) / px_per_x  # noqa: E731
    to_y = lambda r: (x_row - r) / px_per_y  # noqa: E731
    leg = _legend_box(g, x_row, y_col)
    # misfit checks against the label centres "20" (x) and "1.0" (y)
    lab = g[int(x_row) + 70: int(x_row) + 210, :] < 100  # below the markers that sit on the axis
    lab_cols = np.where(lab.any(axis=0))[0]
    groups = [(a, b) for a, b in _runs(np.isin(np.arange(g.shape[1]), lab_cols)) if a > xt[0] + 200]
    x20 = None
    if groups:
        a = groups[0][0]
        b = max(bb for aa, bb in groups if aa - a < 0.12 * g.shape[1])
        x20 = to_x((a + b) / 2.0)
    labr = g[:, : int(y_col) - 30] < 100
    lrows = [ab for ab in _runs(labr.any(axis=1)) if ab[1] < yt[0] - 100]
    y1 = to_y((lrows[0][0] + lrows[0][1]) / 2.0) if lrows else None
    mis_x = abs(x20 - 20) * px_per_x if x20 is not None else 3.0
    mis_y = abs(y1 - 1.0) * px_per_y if y1 is not None else 3.0
    mis_px = max(mis_x, mis_y, 1.0)

    m = _mask(g)
    m[int(x_top) - 2:, :] &= SERIES != "white"  # nothing of a marker's fill below the axis matters for white
    if leg is not None:
        c0, r0, c1, r1 = leg
        m[r0 - 3: r1 + 4, c0 - 3: c1 + 4] = False
    m[:, : int(y_right) + 1] = False if SERIES == "white" else m[:, : int(y_right) + 1]
    lab_, n = ndi.label(m)
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab_ == i)
        if len(ys) < 200:
            continue
        comps.append((len(ys), ys, xs))
    # fill radius from the most complete marker of the series: the largest component that is round
    cand = []
    for area, ys, xs in comps:
        h, w = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
        if abs(h - w) <= max(3, 0.1 * h) and h < 0.1 * g.shape[0] and area > 0.7 * h * w:
            cand.append(max(h, w) / 2.0)
    r = float(np.median(cand)) if cand else 30.0
    keep = np.zeros_like(m)
    for area, ys, xs in comps:
        if area >= 0.12 * np.pi * r * r:
            keep[ys, xs] = True
    edge = keep & ~ndi.binary_erosion(keep)
    by, bx = np.where(edge)
    circles = []
    for cx, cy, u, v in _hough(by, bx, r, g.shape):
        # share of the marker's own fill that is visible
        yy, xx = np.ogrid[int(cy - r): int(cy + r) + 1, int(cx - r): int(cx + r) + 1]
        disc = (yy - cy) ** 2 + (xx - cx) ** 2 <= (r - 2) ** 2
        part = keep[max(int(cy - r), 0): int(cy + r) + 1, max(int(cx - r), 0): int(cx + r) + 1]
        frac = float(part[: disc.shape[0], : disc.shape[1]].sum()) / max(float(disc.sum()), 1.0)
        if frac < 0.15:
            continue
        circles.append((cx, cy, u, frac))
    out = []
    for xv in at:
        want = y_col + float(xv) * px_per_x
        near = [c for c in circles if abs(c[0] - want) < 0.4 * px_per_x]
        if not near:
            out.append({"x": float(xv), "y": None, "note": f"no {SERIES} marker visible at N = {xv}: hidden under other markers or not plotted"})
            continue
        if len(near) > 1:
            near.sort(key=lambda c: abs(c[0] - want))
        cx, cy, u, frac = near[0]
        # the markers sit at whole N, so the centre's column offset from N measures how well it was centred
        sig = np.hypot(u, mis_px) + 1.0 + abs(cx - want)
        if frac < 0.6:
            sig += 0.15 * r
        y = to_y(cy)
        lo, hi = to_y(cy + 2 * sig), to_y(cy - 2 * sig)
        out.append({"x": float(xv), "y": y, "lo": lo, "hi": hi, "px": [cx, cy],
                    "px_lo": cy - 2 * sig, "px_hi": cy + 2 * sig,
                    "note": f"marker centre at N = {to_x(cx):.2f}; {100 * min(frac, 1):.0f}% of its fill visible; "
                            f"calibration misfit {mis_px:.1f} px (x label 20 at {x20 if x20 is None else round(x20, 2)}, "
                            f"y label 1.0 at {y1 if y1 is None else round(y1, 3)})"})
    return out
