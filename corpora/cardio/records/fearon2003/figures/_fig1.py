"""Shared reading code for Fig. 1 of fearon2003 (PDF p. 3): IMR (U) against TMR, one marker per
paired measurement, with the regression line.

The panel is a raster image embedded in the PDF: rendered at 1200 dpi, one image pixel is a block of
about 4 x 4 page pixels (`blk`, measured as the width of the y axis line). Everything below comes from
the image; the only numbers typed in are the printed tick labels.

Calibration
  axes      ink is gray < 128. The x axis is the lowest group of rows with ink over half the width;
            the y axis the leftmost group of columns with ink over 40% of the height.
  x ticks   for each column, the length of the ink run hanging below the x axis; columns whose run
            is at least 0.6 of the longest are labelled (major) ticks, grouped, matched left to right
            to 0, .2, ..., 2. Straight-line fit; the largest misfit is reported.
  y ticks   the same with runs standing left of the y axis, matched bottom to top to 0, 10, ..., 70.
Points
  ink inside the plot frame, opened with a disk of a quarter of the marker diameter, which removes
  the regression line and the "r=0.54 p<0.0001" text (strokes of one or two image pixels) and keeps
  the round markers. The marker diameter d comes from the blobs that are single round markers
  (bounding box nearly square, filled fraction near pi/4). In each blob, markers are placed greedily:
  a disk of diameter d is put where it covers the most ink not yet covered (its centre must lie
  where the disk is at least 90% inked), and placing stops when the next disk would cover less than
  a quarter of a marker's area of new ink. Markers almost entirely hidden behind others cannot be
  found, so the count can be below the 61 measurements.
Intervals (95%)
  a lone marker: its centre +- (one image pixel + the calibration misfit); a marker in a fused blob:
  +- (a quarter of the marker diameter + the misfit).
"""

import numpy as np
from scipy import ndimage
from scipy.signal import fftconvolve

X_LABELS = [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0]
Y_LABELS = [0, 10, 20, 30, 40, 50, 60, 70]


def _groups(idx):
    out, cur = [], []
    for i in idx:
        if cur and i != cur[-1] + 1:
            out.append(cur)
            cur = []
        cur.append(int(i))
    if cur:
        out.append(cur)
    return out


def _run(line):
    n = 0
    while n < len(line) and line[n]:
        n += 1
    return n


def _fit(pos, labels, what):
    if len(pos) != len(labels):
        raise ValueError(f"{what}: {len(pos)} ticks found for {len(labels)} labels: {pos}")
    p = np.array(pos, float)
    v = np.array(labels, float)
    b, a = np.polyfit(p, v, 1)
    mis = float(np.max(np.abs((v - a) / b - p)))
    return a, b, mis


def calibrate(image):
    g = image[..., :3].astype(float).mean(axis=2)
    d = g < 128
    H, W = d.shape
    rs, cs = d.sum(1), d.sum(0)
    xr = _groups(np.flatnonzero(rs > 0.5 * W))[-1]
    yc = _groups(np.flatnonzero(cs > 0.4 * H))[0]
    rc = _groups(np.flatnonzero(cs > 0.4 * H))[-1]
    tr = _groups(np.flatnonzero(rs > 0.5 * W))[0]
    blk = len(yc) // 2 if len(yc) >= 6 else len(yc)
    # x ticks: ink hanging below the axis
    below = np.array([_run(d[xr[-1] + 1:, c]) for c in range(W)])
    below[: yc[0] - 10] = 0
    big = below >= 0.6 * below.max()
    xt = [float(np.mean(gg)) + 0.5 for gg in _groups(np.flatnonzero(big))]
    xa, xb, xm = _fit(xt, X_LABELS, "x axis")
    left = np.array([_run(d[r, : yc[0]][::-1]) for r in range(H)])
    left[xr[-1] + 3:] = 0
    big = left >= 0.6 * left.max()
    yt = sorted([float(np.mean(gg)) + 0.5 for gg in _groups(np.flatnonzero(big))], reverse=True)
    ya, yb, ym = _fit(yt, Y_LABELS, "y axis")
    return {"d": d, "blk": blk, "x": (xa, xb, xm), "y": (ya, yb, ym), "xr": xr, "yc": yc, "rc": rc, "tr": tr}


def _disk(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    return (xx * xx + yy * yy) <= r * r


def markers(cal):
    d = cal["d"].copy()
    blk = cal["blk"]
    box = np.zeros_like(d)
    box[cal["tr"][-1] + 2 * blk: cal["xr"][0] - 2 * blk, cal["yc"][-1] + 2 * blk: cal["rc"][0] - 2 * blk] = True
    d &= box
    lab0, n0 = ndimage.label(ndimage.binary_opening(d, structure=_disk(4 * blk)))
    diam = []
    for k, s in enumerate(ndimage.find_objects(lab0), start=1):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        fill = (lab0[s] == k).sum() / float(h * w)
        if 0.85 < h / w < 1.18 and 0.70 < fill < 0.85:
            diam.append((h + w) / 2.0)
    dm = float(np.median(diam))
    m = ndimage.binary_opening(d, structure=_disk(int(dm / 4)))
    r = int(round(dm / 2.0))
    disk = _disk(r).astype(float)
    area = disk.sum()
    lab, n = ndimage.label(m)
    out = []
    for k, s in enumerate(ndimage.find_objects(lab), start=1):
        r0, c0 = max(s[0].start - r - 2, 0), max(s[1].start - r - 2, 0)
        sub = (lab[r0: s[0].stop + r + 2, c0: s[1].stop + r + 2] == k)
        if sub.sum() < 0.5 * area:
            continue
        inside = fftconvolve(sub.astype(float), disk, mode="same") >= 0.9 * area
        unc = sub.copy()
        cens = []
        while True:
            gain = fftconvolve(unc.astype(float), disk, mode="same")
            gain[~inside] = 0
            i = int(np.argmax(gain))
            if gain.flat[i] < 0.25 * area:
                break
            rr, cc = divmod(i, sub.shape[1])
            cens.append((rr, cc))
            yy, xx = np.ogrid[: sub.shape[0], : sub.shape[1]]
            unc &= (yy - rr) ** 2 + (xx - cc) ** 2 > r * r
        if not cens:
            # a blob too ragged for the 90% rule: one marker at its centroid
            rows, cols = np.nonzero(sub)
            cens = [(rows.mean(), cols.mean())]
        for rr, cc in cens:
            out.append((rr + r0 + 0.5, cc + c0 + 0.5, len(cens)))
    return out, dm, m


def read_points(image):
    cal = calibrate(image)
    pts, dm, _ = markers(cal)
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    blk = cal["blk"]
    res = []
    for row, col, cnt in pts:
        half = float(blk) if cnt == 1 else dm / 4.0
        note = "lone marker" if cnt == 1 else f"one of {cnt} markers placed in a fused blob"
        hy = half + ym
        hx = half + xm
        x = xa + xb * col
        y = ya + yb * row
        ylo, yhi = sorted([ya + yb * (row + hy), ya + yb * (row - hy)])
        res.append({"x": float(x), "y": float(y), "lo": float(ylo), "hi": float(yhi),
                    "px": [float(col), float(row)], "px_lo": float(row - hy), "px_hi": float(row + hy),
                    "note": f"{note}; x +-{abs(xb) * hx:.3g}; marker {dm:.0f} px; misfit x {xm:.1f} px, y {ym:.1f} px"})
    res.sort(key=lambda p: (p["x"], p["y"]))
    return res


def read_line(image, at):
    """The regression line, read in the columns of `at` where no marker or text is near it."""
    cal = calibrate(image)
    _, dm, m = markers(cal)
    d = cal["d"]
    blk = cal["blk"]
    xa, xb, xm = cal["x"]
    ya, yb, ym = cal["y"]
    near = ndimage.binary_dilation(m, iterations=2 * blk)
    out = []
    for x in at:
        col = (x - xa) / xb
        c = int(col)
        rows = np.flatnonzero(d[cal["tr"][-1] + 2 * blk: cal["xr"][0] - blk, c]) + cal["tr"][-1] + 2 * blk
        runs = [gg for gg in _groups(rows) if len(gg) <= 4 * blk and not near[gg, c].any()]
        if len(runs) != 1:
            out.append({"x": x, "y": None, "note": f"{len(runs)} thin ink runs free of markers in this column"})
            continue
        gg = runs[0]
        row = (gg[0] + gg[-1]) / 2.0 + 0.5
        hy = len(gg) / 2.0 + 0.5 * blk + ym
        ylo, yhi = sorted([ya + yb * (row + hy), ya + yb * (row - hy)])
        out.append({"x": x, "y": float(ya + yb * row), "lo": float(ylo), "hi": float(yhi), "px": [float(col), float(row)],
                    "px_lo": float(row - hy), "px_hi": float(row + hy),
                    "note": f"line {len(gg)} px thick; misfit y {ym:.1f} px"})
    return out
