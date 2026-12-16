"""Confusion matrices of Fig. 7 (page 10) and Supplementary Fig. 5 (page 25, two heat maps with their
own colour bar, `nmaps` = 2): the fraction of each actual class (row) assigned to each
predicted class (column), colour coded. One reading per heat map; x is the cell index, row-major
(index = n * (actual - 1) + predicted, classes in the order printed on the axes), y the fraction.

From the image only: the heat maps and the colour bar are the blocks of coloured pixels (max - min
channel >= 8; black text and white paper are excluded); the tall narrow block is the colour bar, the
others are the heat maps, taken top to bottom then left to right (`panel` = 0..3 for Fig. 7a, 4..7 for
Fig. 7b, which shares the colour bar of 7a). Each heat map is an n x n grid of equal cells over its
bounding box. The colour bar is calibrated by the centres of its six labels 1.0, 0.8, ..., 0.0 (dark
glyph groups right of it), straight line, largest misfit added. A cell's colour is the median colour of
its middle half; its value is that of the colour-bar row nearest in RGB; the interval spans all
colour-bar rows within 4 RGB units of the nearest distance, plus the label misfit."""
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


def read(image, at, panel, n, nmaps=8):
    rgb = image[..., :3].astype(float)
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    col = (mx - mn) >= 8
    col = ndimage.binary_opening(col, structure=np.ones((5, 5)))
    lab, k = ndimage.label(col)
    boxes = []
    for sl in ndimage.find_objects(lab):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h > 150 and w > 60:
            boxes.append((sl[0].start, sl[0].stop, sl[1].start, sl[1].stop))
    bars = [b for b in boxes if (b[1] - b[0]) > 4 * (b[3] - b[2])]
    maps = [b for b in boxes if b not in bars and (b[3] - b[2]) > 300]
    if len(bars) != 1:
        raise ValueError(f"found {len(bars)} colour bars")
    r0, r1, c0, c1 = bars[0]
    # heat maps: group into rows by top edge, then left to right
    maps.sort(key=lambda b: (round(b[0] / 300), b[2]))
    if len(maps) != nmaps:
        raise ValueError(f"found {len(maps)} heat maps, expected {nmaps}")
    m0, m1, n0, n1 = maps[panel]
    # colour bar profile and labels
    cc = (c0 + c1) // 2
    prof = np.array([np.median(rgb[r, cc - 10:cc + 10], axis=0) for r in range(r0 + 3, r1 - 3)])
    rows = np.arange(r0 + 3, r1 - 3)
    dark = mx < 90
    reg = dark[r0 - 80:r1 + 80, c1 + 10:c1 + 260]
    labs = [(g[0] + g[-1]) / 2.0 + r0 - 80 for g in _groups(np.nonzero(reg.any(axis=1))[0], 10) if g[-1] - g[0] > 25]
    if len(labs) != 6:
        raise ValueError(f"found {len(labs)} colour-bar labels")
    vals = [1.0, 0.8, 0.6, 0.4, 0.2, 0.0]
    f = np.polyfit(labs, vals, 1)
    mis = float(np.max(np.abs(np.polyval(f, labs) - vals)))
    out = []
    ch, cw = (m1 - m0) / n, (n1 - n0) / n
    for i in range(n):
        for j in range(n):
            ra, rb = int(m0 + (i + 0.25) * ch), int(m0 + (i + 0.75) * ch)
            ca, cb = int(n0 + (j + 0.25) * cw), int(n0 + (j + 0.75) * cw)
            c = np.median(rgb[ra:rb, ca:cb].reshape(-1, 3), axis=0)
            d = np.sqrt(((prof - c) ** 2).sum(axis=1))
            kk = int(d.argmin())
            near = rows[d <= d[kk] + 4]
            v = float(np.clip(np.polyval(f, rows[kk]), 0, 1))
            lo = float(np.clip(np.polyval(f, near.max()), 0, 1)) - mis
            hi = float(np.clip(np.polyval(f, near.min()), 0, 1)) + mis
            out.append({"x": float(n * i + j + 1), "y": v, "lo": min(lo, v), "hi": max(hi, v),
                        "px": [(ca + cb) / 2.0, (ra + rb) / 2.0],
                        "note": f"actual {i + 1}, predicted {j + 1}; colour distance {d[kk]:.1f}"})
    return out
