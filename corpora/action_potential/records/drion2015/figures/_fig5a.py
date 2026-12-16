"""Fig. 5A, Top (page 5, 1200 dpi): one row of a colour-coded parameter map (Left: current threshold Ith,
colour scale -17 to 17 uA/cm2; Right: minimum frequency fmin, colour scale 0 to 70 Hz), read at given gA.
`row` is "bottom" (the lowest row of cells, gCa = 0, the axis label 0) or "top" (the highest row of
cells, gCa = 0.5, the axis label 0.5).

Calibration, all from the image:
- the map is the largest coloured block (pixels neither white, grey nor black); the colour bar is the
  coloured block above it, much wider than tall; its left and right ends are the printed end values
  (labels beside them), with the colour changing linearly in value along it;
- x (gA): the labels 0 and 60 under the map are 0 and 60 mS/cm2; a second reading puts 0 and 60 at the
  map's left and right edges; every pixel between the two columns (and 1/62 of the map width beyond, half
  a cell of the 31 drawn) is sampled;
- the row: pixels 8 to 25 px inside the map's bottom (or top) edge, within the first row of cells.
A pixel's value is the colour bar value whose colour is nearest to it. The value is the median over the
sampled pixels; the interval runs from the smallest to the largest value of any sampled pixel, widened by
every colour-bar value within 12 colour units of a pixel's best match (the bar is drawn in steps), and by
half a step of the bar.
"""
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


def read_row(image, at, row, v_left, v_right):
    rgb = image[..., :3].astype(float)
    H, W = rgb.shape[:2]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    coloured = (mn < 235) & ((mx - mn) > 25)
    lab, n = ndimage.label(coloured)
    sizes = ndimage.sum(coloured, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    sl_map = ndimage.find_objects(lab)[order[0]]
    bar = None
    for k in order[1:6]:
        sl = ndimage.find_objects(lab)[k]
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if w > 5 * h and sl[0].stop <= sl_map[0].start:
            bar = sl
            break
    if bar is None:
        return [{"x": a, "y": None, "note": "no colour bar found"} for a in at]
    br = (bar[0].start + bar[0].stop) // 2
    bc = np.arange(bar[1].start + 3, bar[1].stop - 3)
    bcol = rgb[br - 3:br + 4, bc, :].mean(axis=0)
    bval = v_left + (bc - bc[0]) / (bc[-1] - bc[0]) * (v_right - v_left)
    step = abs(bval[1] - bval[0])
    top, bottom = sl_map[0].start, sl_map[0].stop - 1
    left, right = sl_map[1].start, sl_map[1].stop - 1
    dark = mx < 90
    cols = np.nonzero(dark[bottom + 40:min(H, bottom + 170), :].any(axis=0))[0]
    xl = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 30) if g[-1] - g[0] > 15]
    lab0 = min(xl, key=lambda c: abs(c - left))
    lab60 = max(xl)
    fa = np.polyfit([0.0, 60.0], [lab0, lab60], 1)
    fb = np.polyfit([0.0, 60.0], [left, right], 1)
    rows = range(bottom - 25, bottom - 7) if row == "bottom" else range(top + 8, top + 26)
    half = (right - left) / 62.0
    out = []
    for g in at:
        c1, c2 = sorted([np.polyval(fa, g), np.polyval(fb, g)])
        cs = np.arange(int(np.floor(c1 - half)), int(np.ceil(c2 + half)) + 1)
        cs = cs[(cs > left + 2) & (cs < right - 2)]
        pix = rgb[np.array(list(rows))[:, None], cs[None, :], :].reshape(-1, 3)
        keep = (pix.max(axis=1) > 90)  # not the black arrows
        pix = pix[keep]
        if len(pix) == 0:
            out.append({"x": g, "y": None, "note": "no map pixels"})
            continue
        d = np.linalg.norm(pix[:, None, :] - bcol[None, :, :], axis=2)
        best = d.min(axis=1)
        vals = bval[d.argmin(axis=1)]
        near = d <= best[:, None] + 12
        allv = np.concatenate([bval[near[i]] for i in range(len(pix))])
        y = float(np.median(vals))
        lo = float(min(allv.min(), y) - step / 2)
        hi = float(max(allv.max(), y) + step / 2)
        r = (rows[0] + rows[-1]) / 2.0
        out.append({"x": g, "y": y, "lo": lo, "hi": hi, "px": [float((c1 + c2) / 2), r],
                    "note": (f"{len(pix)} pixels in cols {cs[0]}-{cs[-1]}, worst colour match {best.max():.0f}; map "
                             f"cols {left}-{right}, rows {top}-{bottom}; labels 0/60 at cols {lab0:.0f}/{lab60:.0f}; "
                             f"colour bar cols {bc[0]}-{bc[-1]}")})
    return out
