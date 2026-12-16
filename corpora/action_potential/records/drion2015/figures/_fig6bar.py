"""Fig. 6, Middle (page 6, 1200 dpi): one horizontal bar of a gs(Vth) sensitivity chart (one row of the
figure per call). `which` is "upper" or "lower" (the two bars of the row, upper = the first current
listed, lower = the second); `half_range` is the printed value of the right-hand axis label (the left one
is its negative); `factor` is the multiplier printed beside the upper bar (x200, x5, x10^3, x60; 1 when
none), by which the bar as drawn is divided to give the sensitivity itself.

Calibration, all from the image (no tick marks are drawn): 0 is the vertical line the bars start from
(the darkest long column below the axis arrow); the labels are the ink above the axis line, left of its
arrow head (the last 120 px of the line); the scale is set by the centre of the right-hand label
(+half_range) or by the centre of the left-hand label (-half_range); the interval covers both.
The bar: its coloured fill (a saturated blob), outlined in black; the bar's end is the outer edge of its
fill plus half the outline's width (the outline's centre). Interval: the outline's half width on either
side of that and the two scales.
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


def read_bar(image, at, which, half_range, factor):
    rgb = image[..., :3].astype(int)
    H, W = rgb.shape[:2]
    dark = rgb.max(axis=2) < 90
    sat = (rgb.max(axis=2) - rgb.min(axis=2)) > 60
    rs = dark.sum(axis=1)
    axis_row = int(rs.argmax())
    below = dark[axis_row + 15:, :]
    cs = below.sum(axis=0)
    zc = np.nonzero(cs > 0.6 * cs.max())[0]
    zero = float(np.mean([c for c in zc if abs(c - cs.argmax()) < 15]))
    lw = float(len([c for c in zc if abs(c - cs.argmax()) < 15]))  # width of the zero line ~ outline width
    # labels above the axis, left of the arrow head (the head is the last 120 px of the axis line)
    tip = int(np.nonzero(dark[axis_row, :])[0].max())
    cols = np.nonzero(dark[: axis_row - 15, : tip - 120].any(axis=0))[0]
    labs = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 25) if g[-1] - g[0] > 15]
    left, right = labs[0], labs[-1]
    scales = [half_range / (right - zero), half_range / (zero - left)]
    lab, n = ndimage.label(sat)
    blobs = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if h > 60 and w > 20 and sl[0].start > axis_row:
            # a bar touches the zero line (its fill starts within a few outline widths of it)
            if min(abs(sl[1].start - zero), abs(sl[1].stop - zero)) < 4 * lw:
                blobs.append(sl)
    blobs.sort(key=lambda sl: sl[0].start)
    out = []
    if len(blobs) != 2:
        return [{"x": a, "y": None, "note": f"found {len(blobs)} bars, expected 2"} for a in at]
    sl = blobs[0] if which == "upper" else blobs[1]
    if abs(sl[1].start - zero) < abs(sl[1].stop - zero):  # bar to the right of zero
        end = sl[1].stop - 1 + lw / 2.0
    else:
        end = sl[1].start - lw / 2.0
    vals = [(e - zero) * s / factor for s in scales for e in (end - lw / 2.0, end + lw / 2.0)]
    y = float((end - zero) * np.mean(scales) / factor)
    row = (sl[0].start + sl[0].stop) / 2.0
    for a in at:
        out.append({"x": a, "y": y, "lo": float(min(vals)), "hi": float(max(vals)), "px": [float(end), row],
                    "note": (f"bar end col {end:.1f}, zero line col {zero:.1f} (width {lw:.0f}), labels at cols "
                             f"{left:.0f}/{right:.0f}, axis row {axis_row}; drawn value divided by {factor:g}")})
    return out
