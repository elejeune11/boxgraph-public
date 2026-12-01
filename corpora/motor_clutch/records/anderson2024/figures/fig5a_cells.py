"""Fig. 5A (PDF p. 11): traction strain energy of single U251 cells on alpha-CD44 mAb-coated PAGs,
one black dot per cell (log y axis); x = 1 control, 2 CD44 KO. Every dot is returned, so the number
of cells per group (not printed) is the number of values at each x.

Calibration as in fig5a_median.py: the y axis is the longest dark vertical line in the left half,
its ticks (dark rows crossing a band left of it) are matched top to bottom to 10 ... 0.0001 and
log10(y) is fitted against the row (misfit added to every interval); the two group columns are the
tick marks below the x axis.
Dots: black or red pixels right of the y axis and above the x axis (the red median line and
whiskers are drawn over some dots, so red counts as dot where it covers one); an opening with a
21 px disk then removes the red lines and caps (about 12 px thick or thinner) outside the dots
(43 px across) and keeps the dots. The dot
diameter D is the median height of the isolated blobs. Touching dots are separated by the peaks of
the distance transform (local maxima within 0.6 D, at least 0.3 D deep); each peak is one dot.
A dot belongs to the nearer group column. Value: dot centre +-5 px (the fuzzy edge of the scan)
plus the calibration misfit. A dot hidden entirely behind another cannot be seen, so the counts
are lower bounds.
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


def _disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r


def read(image, at):
    img = image.astype(float)
    mx, mn = img.max(2), img.min(2)
    dark = (mx < 100) & (mx - mn < 40)
    H, W = dark.shape
    colsum = dark.sum(0)
    cand = [c for c in _clusters(np.where(colsum >= 0.6 * colsum[: W // 2].max())[0]) if c[1] < W / 2]
    yc = max(cand, key=lambda c: colsum[c[0]:c[1] + 1].max())
    rowsum = dark.sum(1)
    cand = [r for r in _clusters(np.where(rowsum >= 0.6 * rowsum[H // 2:].max())[0]) if r[0] > H / 2]
    xr = max(cand, key=lambda r: rowsum[r[0]:r[1] + 1].max())
    band = 40
    sub = dark[:, max(0, yc[0] - band): yc[0] - 3]
    yt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(1) >= 0.75 * sub.shape[1])[0]) if b - a < 40]
    labs = np.log10([10, 1, 0.1, 0.01, 0.001, 0.0001])
    if len(yt) != len(labs):
        raise ValueError(f"y ticks {yt}")
    fy = np.polyfit(yt, labs, 1)
    ry = float(np.abs(np.polyval(fy, yt) - labs).max())
    sub = dark[xr[1] + 3: xr[1] + 3 + band, :]
    xt = [(a + b) / 2 for a, b in _clusters(np.where(sub.sum(0) >= 0.75 * band)[0]) if b - a < 40 and a > yc[1] + 5]
    if len(xt) != 2:
        raise ValueError(f"group ticks {xt}")

    red = (img[..., 0] > 120) & (img[..., 1] < 120) & (img[..., 2] < 120)
    blk = ((mx < 110) & (mx - mn < 50)) | red
    blk[:, : yc[1] + 10] = False
    blk[xr[0] - 10:, :] = False
    blk = ndimage.binary_closing(blk, structure=_disk(4))
    blk = ndimage.binary_opening(blk, structure=_disk(10))
    lab, n = ndimage.label(blk)
    hs = sorted((s[0].stop - s[0].start) for s in ndimage.find_objects(lab)
                if (s[0].stop - s[0].start) > 20 and abs((s[0].stop - s[0].start) - (s[1].stop - s[1].start)) < 8)
    D = float(np.median(hs))
    dt = ndimage.distance_transform_edt(blk)
    k = max(3, int(0.6 * D))
    peaks = (dt == ndimage.maximum_filter(dt, size=k)) & (dt >= 0.3 * D)
    plab, pn = ndimage.label(ndimage.binary_dilation(peaks, iterations=2))
    cents = ndimage.center_of_mass(peaks, plab, range(1, pn + 1))
    e = 5 * abs(fy[0]) + ry
    out = []
    for r, c in cents:
        g = 1 if abs(c - xt[0]) < abs(c - xt[1]) else 2
        ly = float(np.polyval(fy, r))
        out.append({"x": float(g), "y": float(10 ** ly), "lo": float(10 ** (ly - e)), "hi": float(10 ** (ly + e)),
                    "px": [float(c), float(r)],
                    "note": f"group {g}: dot at column {c:.0f}, row {r:.0f} (dot diameter {D:.0f} px)"})
    out.sort(key=lambda d: (d["x"], -d["y"], d["px"][0]))
    return out
