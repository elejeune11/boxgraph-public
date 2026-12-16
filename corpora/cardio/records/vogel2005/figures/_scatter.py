"""Shared reading code for the scatter plots of vogel2005 (Figs. 2, 4, 5 and 6).

Each panel is a scanned raster image embedded in the PDF and rendered at 1200 dpi. The panels have
a left (y) axis and a bottom (x) axis, no frame, with tick marks pointing outwards. Everything below
comes from the image; the only numbers typed in (by the per-reading files) are the printed tick
labels, matched in order.

Calibration
  ink       gray < 128.
  x axis    the row group, in the lower part of the image, with the longest horizontal ink run;
            the y axis the column group with the longest vertical ink run, left of the image middle.
  ticks     for each column, the length of the ink run hanging directly below the x axis line;
            columns whose run is at least half the longest are ticks, grouped, matched left to right to
            the printed labels. The same for rows with ink standing directly left of the y axis,
            matched bottom to top. Straight-line fits; the largest misfit (px) is reported.
Points
  ink inside the plot area (right of the y axis, above the x axis), opened with a disk of a
  quarter of the marker diameter, which removes the regression line and the text (thinner strokes)
  and keeps the round filled markers. The marker diameter comes from the blobs that are single
  round markers (nearly square bounding box, filled fraction near pi/4). In each blob, markers are
  placed greedily: a disk of the marker diameter goes where it covers the most ink not yet covered
  (its centre where the disk is at least 90% inked), and placing stops when the next disk would add
  less than `min_new` of a marker area of new ink. Markers almost entirely hidden behind others
  cannot be found, so the count can be below the number of measurements.
Intervals (95%)
  a lone marker: centre +- (an eighth of the marker diameter + the calibration misfit); a marker in a
  fused blob: +- (a quarter of the marker diameter + the misfit).
"""

import numpy as np
from scipy import ndimage
from scipy.signal import fftconvolve


def groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def run(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def longest_run(v):
    best, cur = 0, 0
    for b in v:
        cur = cur + 1 if b else 0
        best = max(best, cur)
    return best


def fit(pos, labels, what):
    if len(pos) != len(labels):
        raise ValueError(f"{what}: {len(pos)} ticks found for {len(labels)} labels: {pos}")
    p = np.array(pos, float)
    v = np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis


def ink(image, thr=128):
    g = image[..., :3].astype(float).mean(axis=2)
    return g < thr


def find_axes(d, y_region=None):
    """The x axis rows and the y axis columns: the longest straight ink runs.
    y_region limits the rows searched for the y axis (a broken axis)."""
    H, W = d.shape
    rl = np.array([longest_run(d[r]) for r in range(H)])
    rl[: H // 3] = 0
    xr = groups(np.flatnonzero(rl >= 0.9 * rl.max()))[-1]
    sub = d if y_region is None else d[y_region[0]: y_region[1]]
    cl = np.array([longest_run(sub[:, c]) for c in range(W)])
    cl[W // 2:] = 0
    yc = groups(np.flatnonzero(cl >= 0.9 * cl.max()))[0]
    return xr, yc


def x_ticks(d, xr, yc, frac=0.5, lim=None):
    below = np.array([run(d[xr[-1] + 1:, c]) for c in range(d.shape[1])])
    if lim:
        below = np.minimum(below, lim)
    below[: max(yc[0] - 15, 0)] = 0
    big = below >= frac * below.max()
    return [float(np.mean(g)) + 0.5 for g in groups(np.flatnonzero(big))]


def y_ticks(d, xr, yc, frac=0.5, rows=None, lim=None):
    left = np.array([run(d[r, : yc[0]][::-1]) for r in range(d.shape[0])])
    if lim:
        left = np.minimum(left, lim)
    left[xr[-1] + 3:] = 0
    if rows is not None:
        keep = np.zeros_like(left)
        keep[rows[0]: rows[1]] = left[rows[0]: rows[1]]
        left = keep
    big = left >= frac * left.max()
    return sorted([float(np.mean(g)) + 0.5 for g in groups(np.flatnonzero(big))], reverse=True)


def calibrate(image, xlabels, ylabels, tick_lim=None):
    d = ink(image)
    xr, yc = find_axes(d)
    xt = x_ticks(d, xr, yc, lim=tick_lim)
    xa, xb, xm = fit(xt, xlabels, "x axis")
    yt = y_ticks(d, xr, yc, lim=tick_lim)
    ya, yb, ym = fit(yt, ylabels, "y axis")
    return {"d": d, "x": (xa, xb, xm), "y": (ya, yb, ym), "xr": xr, "yc": yc}


def disk(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (xx * xx + yy * yy) <= r * r


def marker_diameter(m, lo=20, hi=400):
    lab, _ = ndimage.label(m)
    diam = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if not (lo <= h <= hi):
            continue
        fill = (lab[s] == k).sum() / float(h * w)
        if 0.85 < h / w < 1.18 and 0.68 < fill < 0.86:
            diam.append((h + w) / 2.0)
    if not diam:
        raise ValueError("no single round marker found")
    return float(np.median(diam))


def place(m, dm, min_new=0.25):
    """Greedy disk placement in each blob of mask m; returns (row, col, n_in_blob)."""
    r = int(round(dm / 2.0))
    dk = disk(r).astype(float)
    area = dk.sum()
    lab, _ = ndimage.label(m)
    out = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        r0, c0 = max(s[0].start - r - 2, 0), max(s[1].start - r - 2, 0)
        sub = (lab[r0: s[0].stop + r + 2, c0: s[1].stop + r + 2] == k)
        if sub.sum() < 0.5 * area:
            continue
        inside = fftconvolve(sub.astype(float), dk, mode="same") >= 0.9 * area
        unc = sub.copy()
        cens = []
        while True:
            gain = fftconvolve(unc.astype(float), dk, mode="same")
            gain[~inside] = 0
            i = int(np.argmax(gain))
            if gain.flat[i] < min_new * area:
                break
            rr, cc = divmod(i, sub.shape[1])
            cens.append((rr, cc))
            yy, xx = np.ogrid[: sub.shape[0], : sub.shape[1]]
            unc &= (yy - rr) ** 2 + (xx - cc) ** 2 > r * r
        if not cens:
            rows, cols = np.nonzero(sub)
            cens = [(rows.mean(), cols.mean())]
        for rr, cc in cens:
            out.append((rr + r0 + 0.5, cc + c0 + 0.5, len(cens)))
    return out


def plot_mask(cal, margin=6, top=0, right=None):
    d = cal["d"]
    box = np.zeros_like(d)
    right = d.shape[1] if right is None else right
    box[top: cal["xr"][0] - margin, cal["yc"][-1] + margin: right] = True
    return d & box


def to_points(pts, dm, cal, lone=0.125, fused=0.25, extra=""):
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    res = []
    for row, col, cnt in pts:
        half = dm * (lone if cnt == 1 else fused)
        if cnt < 0:
            note = "marker cut by the x axis line: centre from its top edge plus half the marker diameter"
        elif cnt == 1:
            note = "lone marker"
        else:
            note = f"one of {cnt} markers placed in a fused blob"
        hy, hx = half + ym, half + xm
        ylo, yhi = sorted([ya + yb * (row + hy), ya + yb * (row - hy)])
        res.append({"x": float(xa + xb * col), "y": float(ya + yb * row), "lo": float(ylo), "hi": float(yhi),
                    "px": [float(col), float(row)], "px_lo": float(row - hy), "px_hi": float(row + hy),
                    "note": f"{note}; x +-{abs(xb) * hx:.3g}; marker {dm:.0f} px; misfit x {xm:.1f} px, y {ym:.1f} px{extra}"})
    res.sort(key=lambda p: (p["x"], p["y"]))
    return res


def filled_points(image, xlabels, ylabels, min_new=0.25, open_frac=0.25, tick_lim=None):
    cal = calibrate(image, xlabels, ylabels, tick_lim=tick_lim)
    d = plot_mask(cal)
    m0 = ndimage.binary_opening(d, structure=disk(12))
    dm = marker_diameter(m0)
    m = ndimage.binary_opening(d, structure=disk(max(int(dm * open_frac), 2)))
    pts = place(m, dm, min_new=min_new)
    return to_points(pts, dm, cal)


def open_points(image, xlabels, ylabels, min_new=0.25):
    """Open circles: the ink with the filled markers (and a margin around them) removed, holes filled,
    opened with a disk of a quarter of the marker diameter (which removes lines, text and the rings of
    nothing), then placed like filled markers."""
    cal = calibrate(image, xlabels, ylabels)
    d = plot_mask(cal)
    filled0 = ndimage.binary_opening(d, structure=disk(12))
    dmf = marker_diameter(filled0)
    filled = ndimage.binary_opening(d, structure=disk(max(int(dmf * 0.25), 2)))
    rest = d & ~ndimage.binary_dilation(filled, iterations=4)
    full = ndimage.binary_fill_holes(rest)
    # open circles are drawn the size of the filled ones; a disk of 0.35 of that diameter does not
    # fit inside the filled loops of text glyphs (0, o, e, 9), so they vanish with the opening
    m = ndimage.binary_opening(full, structure=disk(int(dmf * 0.35)))
    dm = dmf
    pts = place(m, dm, min_new=min_new)
    return to_points(pts, dm, cal, extra="; open circle, interior filled before placing")


def h_lines(image, xlabels, ylabels, at, kind):
    """Horizontal dashed (kind 'dashed') or dotted (kind 'dotted_upper', 'dotted_lower') lines.
    Line pieces are the connected ink components, after the filled markers (opened ink, dilated by
    4 px) are removed, that are thin (at most 16 px tall): dashes are at least 60 px long, dots at
    most 20 px. Pieces are grouped by row (within 12 px); a line is a group of at least 8 pieces.
    The dashed line is the group of dashes, the dotted lines the upper and lower group of dots.
    At each requested x the value is the median centre row of the line's pieces within 300 px, with
    an interval of half the piece thickness plus the misfit."""
    cal = calibrate(image, xlabels, ylabels)
    d = plot_mask(cal)
    filled = ndimage.binary_opening(d, structure=disk(12))
    rest = d & ~ndimage.binary_dilation(filled, iterations=4)
    lab, n = ndimage.label(rest)
    pieces = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if h > 16:
            continue
        typ = "dash" if w >= 60 else ("dot" if w <= 20 and h >= 3 else None)
        if typ is None:
            continue
        pieces.append(((s[0].start + s[0].stop) / 2.0, (s[1].start + s[1].stop) / 2.0, typ, h))
    want = "dash" if kind == "dashed" else "dot"
    pcs = sorted([p for p in pieces if p[2] == want])
    groups_, cur = [], []
    for p in pcs:
        if cur and p[0] - cur[-1][0] > 12:
            groups_.append(cur)
            cur = []
        cur.append(p)
    if cur:
        groups_.append(cur)
    lines = [g for g in groups_ if len(g) >= 8]
    if kind == "dashed":
        if len(lines) != 1:
            raise ValueError(f"{len(lines)} dashed lines found")
        line = lines[0]
    else:
        if len(lines) != 2:
            raise ValueError(f"{len(lines)} dotted lines found")
        line = lines[0] if kind == "dotted_upper" else lines[1]
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    out = []
    for x in at:
        col = (x - xa) / xb
        near = [p for p in line if abs(p[1] - col) <= 300]
        if not near:
            out.append({"x": x, "y": None, "note": "no piece of the line within 300 px"})
            continue
        row = float(np.median([p[0] for p in near]))
        hy = float(np.median([p[3] for p in near])) / 2.0 + ym
        ylo, yhi = sorted([ya + yb * (row + hy), ya + yb * (row - hy)])
        out.append({"x": x, "y": float(ya + yb * row), "lo": float(ylo), "hi": float(yhi), "px": [float(col), row],
                    "px_lo": row - hy, "px_hi": row + hy,
                    "note": f"{len(near)} pieces ({want}) of the line within 300 px; misfit y {ym:.1f} px"})
    return out
