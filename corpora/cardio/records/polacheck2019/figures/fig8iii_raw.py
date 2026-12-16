"""Fig. 8 (iii) (p. 23): the black 'Raw' points, integrated dextran intensity in the gel region
(axis title "x 10^7", arbitrary units) against time (s).

Everything comes from the image:
- ink is a pixel darker than 100 (of 255) that is not red; red is R > 150 with G and B < 110;
- the plot box: its left and right edges are the outermost runs of columns whose ink covers 40% of
  the crop height, its top and bottom edges the outermost runs of rows whose ink covers 40% of the
  width;
- x ticks are the short marks rising from the bottom edge (ink in the 6-30 px above it); with the
  left and right box edges they are 6 positions matched to the printed labels 0, 50, ..., 250;
- y ticks are the short marks going right from the left edge (ink in the 6-22 px right of it,
  runs under 15 px tall: the first data point covers the 0 tick, so that tick is not found). The
  two longest are the labelled majors, 6 (upper) and 3; every other tick is then checked to sit on
  an integer, and a straight line through all found ticks with those values gives the calibration
  and its largest misfit (px);
- points: ink inside the box, opened with a 27 px square (removing the box, ticks, the legend text
  strokes; a data point is about 50 px across), connected components of at least 40% of the median
  area, each at its centroid. The legend's point is the one directly above the red legend bar
  (the short horizontal red component left of the legend text) and is dropped.
Interval: 3 px + the axis misfit, in each direction.
"""

import numpy as np
from scipy import ndimage

INK = 100
X_LABELS = [0, 50, 100, 150, 200, 250]
Y_SCALE = 1e7


def _runs(v):
    d = np.diff(np.concatenate([[0], np.asarray(v, int), [0]]))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def read(image, at):
    img = np.asarray(image)[..., :3].astype(float)
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    red = (R > 150) & (G < 110) & (B < 110)
    ink = (img.mean(axis=2) < INK) & ~red
    H, W = ink.shape

    cols = _runs(ink.sum(axis=0) >= 0.4 * H)
    rows = _runs(ink.sum(axis=1) >= 0.4 * W)
    L0, L1 = cols[0]
    R0, R1 = cols[-1]
    T0, T1 = rows[0]
    B0, B1 = rows[-1]

    # x calibration
    band = ink[B0 - 30: B0 - 6, L1 + 3: R0 - 3].any(axis=0)
    xt = [L1 + 3 + (a + b - 1) / 2.0 for a, b in _runs(band) if b - a < 20]
    xpos = [(L0 + L1 - 1) / 2.0] + xt + [(R0 + R1 - 1) / 2.0]
    if len(xpos) != len(X_LABELS):
        raise RuntimeError(f"expected {len(X_LABELS)} x positions, found {xpos}")
    bx, ax = np.polyfit(xpos, X_LABELS, 1)
    mis_x = float(np.max(np.abs((np.array(X_LABELS) - (ax + bx * np.array(xpos))) / bx)))

    # y calibration
    yt = []
    for a, b in _runs(ink[T1 + 3: B0 - 3, L1 + 6: L1 + 22].any(axis=1)):
        if b - a < 15:
            r = T1 + 3 + (a + b - 1) / 2.0
            length = 0
            while ink[int(round(r)), L1 + 1 + length]:
                length += 1
            yt.append((r, length))
    if len(yt) < 4:
        raise RuntimeError(f"too few y ticks: {yt}")
    majors = sorted(sorted(yt, key=lambda t: -t[1])[:2])
    r6, r3 = majors[0][0], majors[1][0]
    vals = [6 - 3 * (r - r6) / (r3 - r6) for r, _ in yt]
    if max(abs(v - round(v)) for v in vals) > 0.05:
        raise RuntimeError(f"minor y ticks off the integers: {vals}")
    ypos = np.array([r for r, _ in yt])
    yv = np.array([round(v) for v in vals], float)
    by, ay = np.polyfit(ypos, yv, 1)
    mis_y = float(np.max(np.abs((yv - (ay + by * ypos)) / by)))

    # points
    m = ink.copy()
    m[:, : L1 + 3] = False
    m[:, R0 - 3:] = False
    m[: T1 + 3] = False
    m[B0 - 3:] = False
    op = ndimage.binary_opening(m, structure=np.ones((27, 27), bool))
    lab, n = ndimage.label(op)
    idx = list(range(1, n + 1))
    areas = np.array(ndimage.sum(op, lab, idx))
    cents = ndimage.center_of_mass(op, lab, idx)

    rl, nr = ndimage.label(red)
    legend = None
    for sl in ndimage.find_objects(rl):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if w > 3 * h and w < 0.2 * (R0 - L1):
            legend = (sl[1].start, sl[1].stop, sl[0].start)

    out = []
    for (r, c), ar in zip(cents, areas):
        if ar < 0.4 * np.median(areas):
            continue
        if legend and legend[0] <= c <= legend[1] and legend[2] - 300 < r < legend[2]:
            continue
        x = ax + bx * c
        y = (ay + by * r) * Y_SCALE
        ty = 3 + mis_y
        lo, hi = sorted([(ay + by * (r + ty)) * Y_SCALE, (ay + by * (r - ty)) * Y_SCALE])
        out.append({"x": float(x), "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(c), float(r)],
                    "note": (f"point at ({c:.1f}, {r:.1f}), opened area {ar:.0f} px; x +- {abs(bx) * (3 + mis_x):.2f} s; "
                             f"{len(xpos)} x positions (misfit {mis_x:.2f} px), {len(yt)} y ticks "
                             f"(misfit {mis_y:.2f} px; the 0 tick is under the first point)")})
    out.sort(key=lambda d: d["x"])
    return out
