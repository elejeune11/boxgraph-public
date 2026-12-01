"""Shared reading code for one panel of Fig. S4, S8 or S9: survival (cumulative probability, log scale)
against lifetime, with blue open circles (individual events) and a red model line.

The figures are rasters. The axes are the grey left and bottom lines. The lifetime axis has short ticks
pointing into the plot (20, 40, 60, ...); zero is the left axis line. The log axis has only faint minor
ticks, so it is calibrated on its labels: each label "10" with its superscript is a cluster of grey
glyphs left of the axis; the big digits "1" and "0" (the glyphs taller than 70% of the tallest) are
centred on the tick, so the middle of their boxes is the row of that decade. The reading file names
the decades of the labels from the top (e.g. [0, -2]) and the values of the lifetime ticks.
"""

import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fig2 import _runs  # noqa: E402
from _mat import Scale  # noqa: E402


def grey(im, level=150):
    g = im.mean(axis=2)
    spread = im.max(axis=2) - im.min(axis=2)
    return (g < level) & (spread < 30)


def red(im):
    return (im[..., 0] > 170) & (im[..., 0] - im[..., 1] > 70) & (im[..., 0] - im[..., 2] > 70)


def calibrate(im, x_ticks, decades):
    H, W, _ = im.shape
    blk = grey(im)
    # the axes: the longest vertical and horizontal grey runs
    colrun = np.array([max((e - s for s, e in _runs(blk[:, c])), default=0) for c in range(W)])
    yc = int(np.argmax(colrun))
    ycols = [c for c in range(max(0, yc - 15), min(W, yc + 15)) if colrun[c] >= 0.7 * colrun[yc]]
    yc0, yc1 = min(ycols), max(ycols)
    s, e = max(_runs(blk[:, yc]), key=lambda r: r[1] - r[0])
    y_top, y_bot = s, e
    rowrun = np.array([max((e - s for s, e in _runs(blk[r])), default=0) for r in range(H)])
    xr = int(np.argmax(rowrun[: y_bot + 20]))
    xrows = [r for r in range(max(0, xr - 15), min(H, xr + 15)) if rowrun[r] >= 0.7 * rowrun[xr]]
    xr0, xr1 = min(xrows), max(xrows)
    xs, xe = max(_runs(blk[xr]), key=lambda r: r[1] - r[0])
    # lifetime scale: the tick marks are often hidden by the red line or the circles, so the scale is
    # calibrated on the tick labels below the axis (0, 20, 40, ...): glyphs within 30 px of each other form
    # one label, centred on its tick
    band = blk[xr1 + 60: xr1 + 300, max(0, yc0 - 80):]
    lab, n = ndi.label(band)
    objs = [sl for sl in ndi.find_objects(lab) if (sl[0].stop - sl[0].start) > 20 and sl[1].start > 0]
    top = min((sl[0].start for sl in objs), default=0)
    # the first text line only (the axis title "Lifetimes (s)" lies below it)
    gl = sorted((sl[1].start, sl[1].stop) for sl in objs if sl[0].start < top + 40)
    labels = []
    for a, b in gl:
        if labels and a - labels[-1][1] < 30:
            labels[-1][1] = max(labels[-1][1], b)
        else:
            labels.append([a, b])
    if len(labels) != len(x_ticks):
        raise ValueError(f"found {len(labels)} lifetime labels, expected {len(x_ticks)}")
    off = max(0, yc0 - 80)
    xa = Scale([off + (a + b - 1) / 2 for a, b in labels], x_ticks)
    zero_check = xa.value((yc0 + yc1) / 2)
    # decade labels: grey glyphs left of the axis, grouped into clusters by rows
    left = blk[:, : max(0, yc0 - 15)].copy()
    left[xr1 + 75:] = False  # the labels of a neighbouring panel's lifetime axis are not decade labels
    lab, n = ndi.label(left)
    boxes = [(sl[0].start, sl[0].stop, sl[1].start, sl[1].stop) for sl in ndi.find_objects(lab)]
    boxes = [b for b in boxes if (b[1] - b[0]) * (b[3] - b[2]) > 150 and b[1] - b[0] > 15]
    boxes.sort()
    clusters = []
    for b in boxes:
        if clusters and b[0] < max(c[1] for c in clusters[-1]) + 10:
            clusters[-1].append(b)
        else:
            clusters.append([b])
    # keep clusters near the axis (labels end within 120 px of it), drop the rotated axis title
    clusters = [c for c in clusters if max(b[3] for b in c) > yc0 - 140 and len(c) >= 2]
    if len(clusters) != len(decades):
        raise ValueError(f"found {len(clusters)} decade labels, expected {len(decades)}")
    rows = []
    for c in clusters:
        hmax = max(b[1] - b[0] for b in c)
        big = [b for b in c if b[1] - b[0] >= 0.7 * hmax]
        rows.append(np.mean([(b[0] + b[1] - 1) / 2 for b in big]))
    ya = Scale(rows, [10.0 ** d for d in decades], log=True)
    cal = (f"lifetime labels misfit {xa.misfit_px:.1f} px (left axis at {zero_check:+.2f} s); log axis from the {len(decades)} decade labels "
           f"({abs(rows[1] - rows[0]) / abs(decades[1] - decades[0]):.0f} px per decade)")
    return xa, ya, (yc0, yc1), (xr0, xr1), (y_top, xe), cal


def legend(im, xrows):
    """A legend box (Fig. S4): two long grey horizontal lines above the axis, joined by grey sides."""
    blk = grey(im)
    H, W = blk.shape
    long = [r for r in range(xrows[0] - 20) if max((e - s for s, e in _runs(blk[r])), default=0) > 0.25 * W]
    if len(long) < 2:
        return None
    r0, r1 = min(long), max(long)
    s, e = max(_runs(blk[r1]), key=lambda t: t[1] - t[0])
    return (s - 10, r0 - 10, e + 10, r1 + 10)


def read_red(image, at, x_ticks, decades, colour="red"):
    im = image[..., :3].astype(int)
    xa, ya, ycols, xrows, (y_top, xe), cal = calibrate(im, x_ticks, decades)
    if colour == "red":
        mask = red(im)
    else:
        # the dashed grey line: grey pixels away from the blue-grey circles (whose blurred edges are grey)
        circles = (im[..., 2] - im[..., 0] > 25) & (im[..., 2] < 220)
        mask = grey(im) & ~ndi.binary_dilation(circles, iterations=8)
    mask[xrows[0] - 2:] = False
    mask[:, : ycols[1] + 4] = False
    mask[: max(0, y_top - 5)] = False
    box = legend(im, xrows)
    if box is not None:
        mask[max(0, box[1]):box[3], max(0, box[0]):box[2]] = False
    # half a label height of uncertainty in placing each decade: the label centre against its tick
    lab_px = 4.0
    out = []
    for x in at:
        c = int(round(xa.px(x)))
        runs = _runs(mask[:, max(0, c - 1):c + 2].any(axis=1))
        if not runs:
            out.append({"x": x, "y": None, "note": f"no {colour} pixels in this column (hidden, a gap, or past the end)"})
            continue
        s, e = max(runs, key=lambda r: r[1] - r[0])
        row = (s + e - 1) / 2
        a, b = _runs(mask[:, max(0, c - 6)]), _runs(mask[:, min(mask.shape[1] - 1, c + 6)])
        slope = 0.0
        if a and b:
            a, b = max(a, key=lambda r: r[1] - r[0]), max(b, key=lambda r: r[1] - r[0])
            slope = abs((b[0] + b[1]) - (a[0] + a[1])) / 2 / 12
        half = (e - s) / 2 + 1.0 + lab_px + slope * (1.0 + xa.misfit_px)
        y = float(ya.value(row))
        lo, hi = sorted((float(ya.value(row + half)), float(ya.value(row - half))))
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(c), float(row)], "px_lo": float(row - half),
                    "px_hi": float(row + half), "note": f"{colour} line {e - s} px thick; {cal}"})
    return out
