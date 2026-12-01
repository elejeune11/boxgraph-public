"""Shared reading code for Fig. S6 (p. 30): transition rates k10 (blue), k12 (green), k20 (red) and k21
(purple) against signed force, panel A (T12 vinculin) and panel B (Vt).

The figure is a raster. The force axis has no tick marks (it lies under the red and purple curves at zero
rate), so the force scale is calibrated on the printed tick labels (-22 ... 22): each label is found as a
group of dark glyphs below the axis and the centre of its bounding box (minus sign included) is matched to
its value. The rate axis is the grey vertical line at zero force; its ticks reach out to its left and are
matched to the printed labels (5 ... 40 in A, 5 ... 20 in B). A tick can be hidden; the zero of the rate
(the row where the red and purple curves lie on the force axis) decides which labels the ticks found
belong to, and is reported as a check. Panel A has an inset (a grey box with the kinetic scheme), which is
left out.
"""

import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _fig2 import Linear, _runs, longest_run  # noqa: E402

COLOURS = {
    "blue": lambda im: (im[..., 2] - im[..., 0] > 60) & (im[..., 2] > 130) & (im[..., 1] < 140),
    "green": lambda im: (im[..., 1] - im[..., 0] > 50) & (im[..., 1] - im[..., 2] > 60),
    "purple": lambda im: (im[..., 0] > 140) & (im[..., 2] > 120) & (im[..., 0] - im[..., 1] > 50)
    & (im[..., 2] - im[..., 1] > 40),
    "red": lambda im: (im[..., 0] > 200) & (im[..., 1] < 100) & (im[..., 2] < 100),
}


def dark(im):
    g = im.mean(axis=2)
    spread = im.max(axis=2) - im.min(axis=2)
    return (g < 150) & (spread < 50)


def calibrate(im, y_labels):
    H, W, _ = im.shape
    blk = dark(im)
    # the rate axis: the column with the longest dark (grey) run
    colrun = np.array([longest_run(blk[:, c]) for c in range(W)])
    yc = int(np.argmax(colrun))
    ycols = [c for c in range(max(0, yc - 30), min(W, yc + 30)) if colrun[c] >= 0.8 * colrun[yc]]
    yc0, yc1 = min(ycols), max(ycols)
    # the axis line is broken where coloured curves cross it: chain its runs across gaps below 40 px
    runs = _runs(blk[:, yc])
    k = max(range(len(runs)), key=lambda i: runs[i][1] - runs[i][0])
    top, bottom = runs[k]
    for s, e in runs[k + 1:]:
        if s - bottom > 40:
            break
        bottom = e
    # the axis ends a little below zero rate; ticks are looked for above the last gap in the chain (where
    # the red and purple curves cover the axis), so that label glyphs near the axis end are not taken
    gaps = [(runs[i][1], runs[i + 1][0]) for i in range(len(runs) - 1) if runs[i][0] >= top and runs[i + 1][1] <= bottom]
    search_end = (gaps[-1][0] + gaps[-1][1]) / 2 if gaps else bottom

    # force labels: dark glyphs in a band below the bottom of the rate axis
    band = blk[bottom + 30: bottom + 330]
    lab, n = ndi.label(band)
    objs = [sl for sl in ndi.find_objects(lab) if sl is not None]
    boxes = sorted((sl[1].start, sl[1].stop, sl[0].start, sl[0].stop) for sl in objs)
    # keep the first text line (the tick labels), not the axis title below them
    r_top = min(b[2] for b in boxes)
    boxes = [b for b in boxes if b[2] < r_top + 60]
    # glyphs closer than 40 px belong to one label, minus sign included (centring on the digits alone
    # fits the labels worse: 16.8 px misfit against 13.6 px in panel A)
    labels = []
    for b in boxes:
        if labels and b[0] - labels[-1][1] < 40:
            labels[-1][1] = max(labels[-1][1], b[1])
        else:
            labels.append([b[0], b[1]])
    xl = list(range(-22, 23, 2))
    if len(labels) != len(xl):
        raise ValueError(f"found {len(labels)} force labels, expected {len(xl)}")
    centres = [(a + b - 1) / 2 for a, b in labels]
    xa = Linear(centres, xl)

    # zero rate: the lowest band of red and purple pixels at -10 pN, where both curves lie on the axis
    cz = int(round(xa.px(-10)))
    zcol = im[:, cz - 2:cz + 3]
    zr = _runs((COLOURS["red"](zcol) | COLOURS["purple"](zcol)).any(axis=1))
    zero_row = (zr[-1][0] + zr[-1][1] - 1) / 2
    # rate ticks: rows where a dark run reaches 12-80 px to the left of the axis, above the force axis
    # line (which in panel B shows left of the rate axis)
    left = np.zeros(H, int)
    for r in range(max(0, top - 5), int(min(search_end, zero_row)) - 20):
        k = 0
        while yc0 - 1 - k >= 0 and blk[r, yc0 - 1 - k]:
            k += 1
        left[r] = k
    groups = [(s, e) for s, e in _runs((left >= 12) & (left <= 80)) if e - s >= 2]
    ticks = sorted((s + e - 1) / 2 for s, e in groups)
    if not 3 <= len(ticks) <= len(y_labels):
        raise ValueError(f"found {len(ticks)} rate ticks at {[round(t) for t in ticks]}, expected {len(y_labels)}")
    # the ticks found are matched to the run of consecutive labels whose fit puts zero rate nearest that row
    down = sorted(y_labels, reverse=True)
    best = None
    for off in range(len(y_labels) - len(ticks) + 1):
        fit = Linear(ticks, down[off: off + len(ticks)])
        z = abs(fit.value(zero_row))
        if best is None or z < best[0]:
            best = (z, off, fit)
    _, off, ya = best
    missing = [v for v in y_labels if v not in down[off: off + len(ticks)]]
    y0_check = ya.value(zero_row)
    zero_check = xa.value((yc0 + yc1) / 2)
    cal = (f"force labels misfit {xa.misfit_px:.1f} px (axis line at {zero_check:+.2f} pN); rate ticks misfit "
           f"{ya.misfit_px:.1f} px (force axis at {y0_check:+.2f} /s)")
    if missing:
        cal += f"; rate tick(s) {missing} not found (hidden), not used"
    return xa, ya, (yc0, yc1), int(zero_row), cal


def inset(im):
    """The inset of panel A: a grey rectangle in the right half, above the curves."""
    blk = dark(im)
    H, W = blk.shape
    rows = [r for r in range(int(0.7 * H)) if longest_run(blk[r, W // 2:]) > 0.12 * W]
    if not rows:
        return None
    r0, r1 = min(rows), max(rows)
    # (the rate axis lies at the middle of the crop: the box's sides are looked for right of it)
    cols = [c for c in range(W // 2 + 100, W) if longest_run(blk[r0:r1 + 1, c]) > 0.8 * (r1 - r0)]
    return (min(cols) - 10, r0 - 10, max(cols) + 10, r1 + 10)


def read_curve(image, at, y_labels, colour, with_inset=False):
    im = image[..., :3].astype(int)
    xa, ya, ycols, zero_row, cal = calibrate(im, y_labels)
    mask = COLOURS[colour](im)
    mask[zero_row + 30:] = False
    if with_inset:
        c0, r0, c1, r1 = inset(im)
        mask[max(0, r0):r1, max(0, c0):c1] = False
    out = []
    for x in at:
        c = int(round(xa.px(x)))
        col = mask[:, max(0, c - 1):c + 2].any(axis=1)
        runs = _runs(col)
        if not runs:
            out.append({"x": x, "y": None, "note": f"no {colour} pixels in this column (hidden under another curve "
                        "or outside the plot)"})
            continue
        s, e = max(runs, key=lambda r: r[1] - r[0])
        row = (s + e - 1) / 2
        half = (e - s) / 2 + 2.0 + ya.misfit_px
        cl, cr = max(0, c - 8), min(mask.shape[1] - 1, c + 8)
        a, b = _runs(mask[:, cl]), _runs(mask[:, cr])
        slope = 0.0
        if a and b:
            a = max(a, key=lambda r: r[1] - r[0])
            b = max(b, key=lambda r: r[1] - r[0])
            slope = abs(((b[0] + b[1]) - (a[0] + a[1])) / 2) / max(cr - cl, 1)
        half += slope * (2.0 + xa.misfit_px)
        y = float(ya.value(row))
        lo, hi = sorted((float(ya.value(row + half)), float(ya.value(row - half))))
        note = f"{colour} curve, {e - s} px thick; {cal}"
        if e > zero_row - 20:
            note += "; on the force axis, where the red and purple curves overlap it: a near-zero rate"
        if len(runs) > 1:
            note += f"; {len(runs)} {colour} runs in the column, the thickest read"
        out.append({"x": x, "y": y, "lo": lo, "hi": hi, "px": [float(c), float(row)],
                    "px_lo": float(row - half), "px_hi": float(row + half), "note": note})
    return out
