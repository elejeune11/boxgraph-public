"""Fig. 2e (page 4): per-feature errors of the example cell after stage 1 (lavender) and stage 2 (red).
The features have no x labels; x of each reading is the feature's position, 1 to 12 from left to right
(1-7: features of both stages, left of the dotted line; 8-12: stage-2 features), taken from the columns
of the twelve red dots.

Calibration, from the image only: y from the light-grey grid lines (rows where most of the width is
light grey) matched in order to the labels 20, 15, 10, 5, and the black x axis line as 0; straight line,
largest misfit added.
Dots: red r > 150, g, b < 80; lavender b > g + 25, r > g + 10, min > 140. The dot radius R is half the
median height of the red dots that do not touch the axis. A dot's centre row is its top row + R (the
red dots are drawn over the lavender ones and the x axis may hide the lower half of a dot at 0); its
column is its centroid. Lavender dots are read only where their top is above the red dot of the same
feature (otherwise they are hidden behind it); the others are not reported. Interval +-3 px plus the
misfit."""
import numpy as np
from scipy import ndimage


def _groups(idx, gap):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def read(image, at, which):
    rgb = image[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    dark = mx < 60
    rs = dark.sum(axis=1)
    arow = int(rs.argmax())
    arows = [x for x in np.nonzero(rs > 0.7 * rs.max())[0] if abs(x - arow) < 15]
    a_top, a_bot = min(arows), max(arows)
    grey = (mn > 180) & (mx < 225) & (mx - mn < 12)
    gs = grey.sum(axis=1)
    grid = sorted((gg[0] + gg[-1]) / 2.0 for gg in _groups(np.nonzero(gs > 0.4 * grey.shape[1])[0], 2))
    if len(grid) != 4:
        raise ValueError(f"found {len(grid)} grid lines")
    rows = grid + [(a_top + a_bot) / 2.0]
    vals = [20.0, 15.0, 10.0, 5.0, 0.0]
    f = np.polyfit(rows, vals, 1)
    mis = float(np.max(np.abs(np.polyval(f, rows) - vals)))
    red = (r > 150) & (g < 80) & (b < 80)
    lav = (b > g + 25) & (r > g + 10) & (mn > 140)
    red[a_top:, :] = False
    lav[a_top:, :] = False

    def blobs(m):
        lab, n = ndimage.label(m)
        out = []
        for sl in ndimage.find_objects(lab):
            h = sl[0].stop - sl[0].start
            w = sl[1].stop - sl[1].start
            if w > 15:
                out.append((sl[0].start, sl[0].stop, (sl[1].start + sl[1].stop - 1) / 2.0, w))
        return out

    rb = sorted(blobs(red), key=lambda t: t[2])
    if len(rb) != 12:
        raise ValueError(f"found {len(rb)} red dots")
    R = float(np.median([(t[1] - t[0]) / 2.0 for t in rb if t[1] < a_top - 2]))
    out = []
    if which == "red":
        for k, (t0, t1, c, w) in enumerate(rb):
            row = t0 + R
            v = float(np.polyval(f, row))
            d = 3 * abs(f[0]) + mis
            out.append({"x": float(k + 1), "y": v, "lo": v - d, "hi": v + d, "px": [c, row],
                        "note": f"red dot of feature {k + 1}" + ("; lower half hidden by the axis" if t1 >= a_top - 2 else "")})
        return out
    for t0, t1, c, w in blobs(lav):
        k = int(np.argmin([abs(c - q[2]) for q in rb]))
        if abs(c - rb[k][2]) > R or t0 >= rb[k][0] - 2:
            continue
        row = t0 + R
        v = float(np.polyval(f, row))
        d = 3 * abs(f[0]) + mis
        out.append({"x": float(k + 1), "y": v, "lo": v - d, "hi": v + d, "px": [c, row],
                    "note": f"lavender dot of feature {k + 1} (top above the red dot)"})
    return sorted(out, key=lambda q: q["x"])
