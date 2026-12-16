"""ARI / AVOI line plots of Figs. 6 and 7 (bottom panels) and similar R-style panels.

Each panel is a black frame with outward tick marks: on the left frame line for the adjusted
VOI (black labels), on the right frame line for the adjusted Rand index (red labels), and on
the bottom frame line one tick per category (GLIF1, GLIF2, ...). The curves are polylines
with a vertex at each category tick.

Calibration, from the image only:
- the frame: left and right frame lines are the longest black columns in each half, the
  bottom frame line the longest black row in the lower half;
- left and right y axes: the outward ticks on the frame line, matched in order to the
  printed labels the caller passes (bottom to top); straight-line fits, misfit kept;
- x: the outward ticks on the bottom frame line are the categories 1, 2, ... left to right.
The legend (a black-outlined box in a corner) is blanked: it is found as the longest black
horizontal run inside the frame other than the frame lines, and everything on its side of
that run (towards the frame corner it touches) is ignored.

Reading: a curve's colour mask inside the frame; at each category, as in _lib.vertex, each
neighbouring segment is fitted column by column and extrapolated to the category's column
(one side at the first and last category). The black curve's mask excludes the frame lines.
"""

from __future__ import annotations

import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)

COLORS = {"black": "black", "red": (255, 0, 0), "gray": (190, 190, 190), "pink": (255, 192, 203)}


def calibrate(image, left_labels, right_labels, ncat):
    blk = L.mask_black(image, 100)
    H, W = blk.shape
    la = L.vaxis(blk, (0, W // 2), pick="first")
    ra = L.vaxis(blk, (W // 2, W), pick="last")
    ba = L.haxis(blk, (H // 2, H), pick="last")
    ylab_l = sorted(r for r, _ in la["out"])
    ylab_r = sorted(r for r, _ in ra["in"])
    y_left = L.fit_axis(ylab_l, list(left_labels)[::-1]) if left_labels else None
    y_right = L.fit_axis(ylab_r, list(right_labels)[::-1]) if right_labels else None
    xt = sorted(c for c, _ in ba["down"] if la["c1"] + 5 < c < ra["c0"] - 5)
    if len(xt) != ncat:
        raise L.D.CalibrationError(f"found {len(xt)} category ticks {xt}, expected {ncat}")
    x_axis = L.D.Axis("linear", list(zip(xt, range(1, ncat + 1))))
    top = min(la["rows"][0], ra["rows"][0])
    box = (la["c1"] + 1, top + 3, ra["c0"] - 1, ba["r0"] - 1)
    return x_axis, y_left, y_right, box, blk


def legend_blank(blk, box):
    """A boolean mask that is True outside the legend."""
    c0, r0, c1, r1 = box
    keep = np.ones_like(blk, dtype=bool)
    best = None
    for r in range(r0 + 6, r1 - 6):
        n, a, b = L.D._longest_run(blk[r, c0 + 4:c1 - 4], gap=0)
        if n >= 0.2 * (c1 - c0) and (best is None or n > best[0]):
            best = (n, r, a + c0 + 4, b + c0 + 4)
    if best is None:
        return keep
    n, r, a, b = best
    top_half = r < (r0 + r1) / 2
    left_side = (a - c0) < (c1 - b)
    rows = slice(r0 - 3, r + 4) if top_half else slice(r - 3, r1 + 3)
    cols = slice(c0 - 3, b + 4) if left_side else slice(a - 3, c1 + 3)
    keep[rows, cols] = False
    return keep


def read(image, at, color, side, left_labels, right_labels, ncat, far_frac=0.8):
    present = ["black", "red", "gray", "pink"] if ncat == 6 else ["black", "red"]
    x_axis, y_left, y_right, box, blk = calibrate(image, left_labels, right_labels, ncat)
    y_axis = y_left if side == "left" else y_right
    col = COLORS[color]
    m = blk.copy() if col == "black" else L.mask_color(image, col, 40)
    c0, r0, c1, r1 = box
    inner = np.zeros_like(m, dtype=bool)
    inner[r0 + 4:r1 - 3, c0 + 4:c1 - 3] = True
    m &= inner & legend_blank(blk, box)
    # every other curve's ink, and the drawn width of this one
    other = np.zeros_like(m, dtype=bool)
    for k in present:
        cc = COLORS[k]
        if cc != col:
            other |= (L.mask_black(image, 60) if cc == "black" else L.mask_color(image, cc, 15))
    other &= inner & legend_blank(blk, box)
    lw = L.line_width_px(m)
    spacing = abs(x_axis.to_pixel(2) - x_axis.to_pixel(1))
    far = int(far_frac * spacing)
    out = []
    xm = L.misfit(x_axis)
    for s in at:
        x = float(s)
        c = x_axis.to_pixel(x)
        fits = []
        for sgn in (-1, 1):
            b = (c0, r0, int(c) + 1, r1) if sgn < 0 else (int(c), r0, c1, r1)
            v = L.vertex(m, c, b, near=8, far=far, min_run=2)
            if v is not None:
                fits.append(v)
        if not fits:
            out.append({"x": x, "y": None, "note": "curve not found next to this category"})
            continue
        rows = [f[0] for f in fits]
        row = sum(rows) / len(rows)
        spread = (max(rows) - min(rows)) / 2
        half = spread + max(f[1] for f in fits)
        note = f"{len(fits)} side(s), agreeing within {2 * spread:.1f} px; x misfit {xm:.1f} px"
        # another curve drawn over this one next to the vertex: the visible part is off-centre
        ri, ci = int(round(row)), int(round(c))
        win = (slice(max(ri - lw - 2, 0), ri + lw + 3), slice(max(ci - 40, 0), ci + 41))
        if (other[win] & ~m[win]).sum() >= 3 * lw:
            half += lw
            note += f"; another curve overlaps here, interval widened by the line width ({lw} px)"
        out.append(L.reading(x, y_axis, row, half, c, note=note))
    return out
