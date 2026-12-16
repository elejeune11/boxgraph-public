"""SI Fig. 17 (p. 35): bootstrap medians (open circles) with bars from the 5th to the 95th
percentile, per parameter set; black: adjusted VOI (left axis), red: adjusted Rand index
(right axis, red), the red marker just right of the black one at each category. Vector R graphics.

Calibration, from the image only:
- the plot frame: the left frame line is the first longest black column, the bottom axis the
  lowest long black row; categories are its downward tick marks, left to right;
- the left (black) axis: the outward ticks on the left frame line, matched in order to the
  printed labels;
- the right axis is the rightmost long black column (the line is black, its labels red); its
  outward (right) ticks are matched to the red labels; straight-line fits, misfit kept.

The legend box (top left; its bottom edge is the second group of long black rows from the top,
after the top frame line) is blanked first.

Reading one marker (colour mask: black max channel < 100; red within 90 of pure red):
- the bar is the column, between 15 px left and 60 px right of the category tick, with the
  longest run of the mask (gaps up to 40 px bridged, as the open circle interrupts it); the
  bar's ends are the run's ends (the caps);
- the circle is the run of rows, away from the caps, where the mask is wider than three line
  widths around the bar column; its centre (midway between its first and last row) is the median;
- intervals: the centre's 95% interval is one line width plus the misfit; each bar end is read
  to within one line width (its outer bound adds another line width).
"""

from __future__ import annotations

import importlib.util
import os

import numpy as np

_s = importlib.util.spec_from_file_location("_lib", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_lib.py"))
L = importlib.util.module_from_spec(_s)
_s.loader.exec_module(L)


def _mask(image, color):
    return L.mask_black(image, 100) if color == "black" else L.mask_color(image, (255, 0, 0), 90)


def calibrate(image, ncat, left_labels, right_labels):
    blk = _mask(image, "black")
    red = _mask(image, "red")
    H, W = blk.shape
    fl = L.vaxis(blk, (0, W // 2), pick="first")
    ba = L.haxis(blk, (H // 2, H), pick="last")
    ra = L.vaxis(blk, (W // 2, W), pick="last")
    y_left = L.fit_axis([r for r, _ in fl["out"]], list(left_labels)[::-1])
    y_right = L.fit_axis([r for r, _ in ra["in"]], list(right_labels)[::-1])
    xt = sorted(c for c, _ in ba["down"] if fl["c1"] + 5 < c)
    if len(xt) > ncat:
        xt = L.D.regular_ticks(xt)
    if len(xt) != ncat:
        raise L.D.CalibrationError(f"found {len(xt)} category ticks, expected {ncat}")
    return xt, y_left, y_right, (fl["c1"] + 2, ba["r0"] - 2)


def read(image, at, color, ncat, left_labels, right_labels):
    xt, y_left, y_right, (c0, rbot) = calibrate(image, ncat, left_labels, right_labels)
    ax = y_left if color == "black" else y_right
    m = _mask(image, color)
    # the legend: a black box in the top left corner; its bottom edge is the longest black
    # row in the upper half inside the frame (other than the frame); blank the box
    blk = _mask(image, "black")
    H, W = blk.shape
    long_rows = []
    for r in range(10, H // 2):
        n, a, b = L.D._longest_run(blk[r, c0 + 6:], gap=0)
        if n > 0.15 * W:
            long_rows.append((r, a + c0 + 6, b + c0 + 6))
    groups = L._groups([r for r, _, _ in long_rows], gap=2)
    if len(groups) >= 2:  # the first is the top frame line, the next the legend's bottom edge
        r_leg = groups[1][1]
        b_leg = max(b for r, a, b in long_rows if groups[1][0] <= r <= groups[1][1])
        m[: r_leg + 6, : b_leg + 6] = False
    lw = L.line_width_px(m)
    mis = L.misfit(ax)
    out = []
    for s in at:
        i = int(round(float(s))) - 1
        t = xt[i]
        best = None
        for c in range(int(t) - 15, int(t) + 60):
            n, a, b = L.D._longest_run(m[:rbot, c], gap=40)
            if best is None or n > best[0]:
                best = (n, a, b, c)
        n, top, bot, bc = best
        if n < 4 * lw:
            out.append({"x": float(s), "y": None, "note": "no bar found at this category"})
            continue
        rows = []
        for r in range(top + 3 * lw, bot - 3 * lw):
            idx = np.where(m[r, bc - 40:bc + 41])[0]
            if len(idx) and idx.max() - idx.min() > 3 * lw:
                rows.append(r)
        if not rows:
            out.append({"x": float(s), "y": None, "note": "circle not found on the bar"})
            continue
        grp = max(L._groups(rows, gap=2), key=lambda g: g[1] - g[0])
        rc = (grp[0] + grp[1]) / 2
        rd = L.reading(float(s), ax, rc, float(lw), bc, note=f"circle rows {grp[0]}-{grp[1]}, bar {top}-{bot}")
        v = ax.to_value
        rd.update({"bar_lo": float(v(bot - lw / 2)), "bar_hi": float(v(top + lw / 2)),
                   "bar_lo_outer": float(v(bot + lw + mis)), "bar_hi_outer": float(v(top - lw - mis))})
        out.append(rd)
    return out
