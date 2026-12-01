"""Shared reading code for Fig. 2E-F (PDF p. 7): simulated RMC (black markers joined by a black line)
against the total number of motors (E) or clutches (F).

Calibration: the y axis is the longest dark vertical line in the left half; the x axis the longest
dark row in the lower half. Ticks: dark rows crossing a band left of the y axis, matched top to
bottom to the printed y labels; dark columns crossing a band below the x axis, matched left to
right to the printed x labels (only the labelled major ticks reach across the band). Straight
lines are fitted; the misfit is added to every interval.
Markers: the dark mask is opened with a square of 0.6 marker widths, which removes the joining
line, the axis lines and the error bars (all thinner) and keeps the filled markers; blobs whose
width and height are between 0.5 and 1.6 marker widths are markers (this drops the arrow heads of
the 'more/less sensitive' arrows, which are wider). Value: blob centre, +-3 px plus misfit.
Error bars (Fig. 2F) are not read: most are hidden by the markers.
"""
import numpy as np
from scipy import ndimage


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


def read_markers(img, xlabels, ylabels, marker_px, band=45):
    img = img.astype(float)
    mx, mn = img.max(2), img.min(2)
    dark = (mx < 100) & (mx - mn < 40)
    H, W = dark.shape
    colsum = dark.sum(0)
    cand = [c for c in _clusters(np.where(colsum >= 0.6 * colsum[: W // 2].max())[0]) if c[1] < W / 2]
    yc = max(cand, key=lambda c: colsum[c[0]:c[1] + 1].max())
    rowsum = dark.sum(1)
    cand = [r for r in _clusters(np.where(rowsum >= 0.6 * rowsum[H // 2:].max())[0]) if r[0] > H / 2]
    xr = max(cand, key=lambda r: rowsum[r[0]:r[1] + 1].max())
    sub = dark[:, max(0, yc[0] - band): yc[0] - 3]
    yt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(1) >= 0.75 * sub.shape[1])[0]) if b - a < 40]
    sub = dark[xr[1] + 3: xr[1] + 3 + band, :]
    xt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(0) >= 0.75 * band)[0]) if b - a < 40]
    if len(yt) != len(ylabels) or len(xt) != len(xlabels):
        raise ValueError(f"ticks: x {len(xt)} {xt} for {xlabels}; y {len(yt)} {yt} for {ylabels}")
    fx = np.polyfit(xt, xlabels, 1)
    fy = np.polyfit(yt, ylabels, 1)
    rx = float(np.abs(np.polyval(fx, xt) - np.array(xlabels, float)).max())
    ry = float(np.abs(np.polyval(fy, yt) - np.array(ylabels, float)).max())
    k = max(3, int(0.6 * marker_px))
    op = ndimage.binary_opening(dark, structure=np.ones((k, k), bool))
    op[:, : yc[0] - 5] = False
    lab, n = ndimage.label(op)
    out = []
    for sl in ndimage.find_objects(lab):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if not (0.5 * marker_px <= h <= 1.6 * marker_px and 0.5 * marker_px <= w <= 1.6 * marker_px):
            continue
        r = (sl[0].start + sl[0].stop - 1) / 2
        c = (sl[1].start + sl[1].stop - 1) / 2
        x = float(np.polyval(fx, c))
        y = float(np.polyval(fy, r))
        e = 3 * abs(fy[0]) + ry
        out.append({"x": x, "y": y, "lo": y - e, "hi": y + e, "px": [float(c), float(r)],
                    "note": f"marker {w}x{h} px; x read as {x:.0f} (+-{3 * abs(fx[0]) + rx:.0f})"})
    out.sort(key=lambda d: d["x"])
    return out
