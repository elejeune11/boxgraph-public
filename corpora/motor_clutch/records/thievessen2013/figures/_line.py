"""Shared reading code for the regression lines drawn in the growth-vs-flow scatter plots
(Fig. 8 B, 8 E): raster images embedded in the PDF, one source pixel about 5 px at 1500 dpi.

Calibration: both axes with _bind.calibrate (axis lines = longest dark runs; tick marks just
outside them; the printed labels a reading file supplies matched in order and a straight
line fitted per axis; the worst residual is the misfit).

The line: pixels of the line's colour inside the plot box, minus the scatter markers (the
colour mask opened with a disk wider than the line finds the markers; they and a 6-px rim
are removed). A straight line is fitted through what remains by trimmed least squares
(three passes, keeping pixels within 3 line widths of the previous fit), only to tell the
line from stray text or marker edges. Each requested x is then read in its own column: the
run of line pixels nearest the fitted row; the value is the run's centre, its interval the
run's half length plus one source pixel plus the y misfit. A column with no run near the
fit (a marker covering the line) is reported unread.
"""

import importlib.util
from pathlib import Path

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("thievessen2013_bind", Path(__file__).with_name("_bind.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)

SRC = 5.0


def color_mask(img, color):
    a = np.asarray(img, dtype=float)[..., :3]
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    if color == "black":
        return (a.mean(axis=2) < 90) & (a.max(axis=2) - a.min(axis=2) < 40)
    if color == "red":
        return (R > 150) & (G < 90) & (B < 90)
    raise ValueError(color)


def read_line(img, at, y_labels, x_labels, color, marker_radius=9):
    fits, ycols, xrows = K.calibrate(img, y_labels, x_labels)
    ay, by, my = fits["y"]
    ax, bx, mx = fits["x"]
    m = color_mask(img, color)
    m[:, :ycols[1] + 8] = False
    m[xrows[0] - 6:, :] = False
    y_top = (y_labels and (float(y_labels[-1]) - by) / ay) or 0
    m[:max(0, int(y_top) - 5), :] = False
    yy, xx = np.ogrid[-marker_radius:marker_radius + 1, -marker_radius:marker_radius + 1]
    disk = xx * xx + yy * yy <= marker_radius * marker_radius
    blobs = ndimage.binary_opening(m, structure=disk)
    line = m & ~ndimage.binary_dilation(blobs, iterations=6)
    rows, cols = np.nonzero(line)
    if len(rows) < 50:
        return [{"x": x, "y": None, "note": "no line pixels found"} for x in at]
    # a straight line through the most pixels (RANSAC with a fixed seed, so the reading is
    # repeatable), then refined: text strokes and marker rims have far fewer pixels on one line
    rng = np.random.default_rng(0)
    best, keep = -1, None
    for _ in range(1500):
        i, j = rng.integers(0, len(rows), 2)
        if abs(int(cols[i]) - int(cols[j])) < 100:
            continue
        p = np.polyfit([cols[i], cols[j]], [rows[i], rows[j]], 1)
        k = np.abs(rows - np.polyval(p, cols)) < 8
        if k.sum() > best:
            best, keep = int(k.sum()), k
    for _ in range(3):
        p = np.polyfit(cols[keep], rows[keep], 1)
        keep = np.abs(rows - np.polyval(p, cols)) < 15
    out = []
    for x in at:
        c = int(round((x - bx) / ax))
        pred = np.polyval(p, c)
        runs = [(s, e) for s, e in K._runs(line[:, c]) if e - s >= 2 and abs((s + e - 1) / 2 - pred) < 15]
        if not runs:
            out.append({"x": x, "y": None, "note": "no line pixels near the fitted line in this column (a marker covers it)"})
            continue
        s, e = min(runs, key=lambda t: abs((t[0] + t[1] - 1) / 2 - pred))
        row = (s + e - 1) / 2
        half = (e - s) / 2 + SRC + my / abs(ay)
        y = ay * row + by
        lo, hi = sorted((ay * (row + half) + by, ay * (row - half) + by))
        out.append({"x": x, "y": float(y), "lo": float(lo), "hi": float(hi), "px": [c, float(row)],
                    "px_lo": float(row - half), "px_hi": float(row + half),
                    "note": f"run of {e - s} px; misfit y {my:.3g}, x {mx:.3g}"})
    return out
