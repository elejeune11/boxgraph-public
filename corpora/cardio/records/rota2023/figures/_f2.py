"""Shared code for Fig. 2 (PDF p. 4): six single-series histograms (grey bars, black outlines) of
vessel radius and length for the 2D, 3D downsampled and 3D analyses of one network, each with a
mean marker and horizontal error bar above it (orange for radius, blue for length) and a dashed
line down from the marker.

Calibration (the ticks are hidden under the solid grid lines): the lines of non-paper pixels
(grey under 248) spanning over 60% of the crop and at most 20 px thick are the frame and the grid.
The outermost columns are the frame (unlabelled limits); the columns between are the grid lines at
the printed x labels, matched in order. The top row is the frame (unlabelled); the bottom row is the
x axis at 0, and the rows between are the grid lines at the printed y labels, matched from the
bottom.

Bars: bin edges are the dark vertical outlines 25 px above the axis (12-40 px wide); bins are the
gaps between neighbouring edges of about one bin width (the median gap), plus one at each end where
bar pixels stand just above the axis. In each bin's middle columns (+/- 6 px), going up from the
axis over non-paper pixels (gaps up to 4 px), the top of the bar is the centre of the topmost dark
run (its outline). A bin with no face above the axis outline is left out. Interval: half the
outline's thickness + 2 px + the calibration misfit.

Mean marker: see _hist.marker (the band is the rows above the tallest bar).
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("rota_hist", Path(__file__).with_name("_hist.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)
F = H.F


def calibrate(image, x_labels, y_labels):
    g = F.gray(image)
    ink = g < 248
    # the x axis (the last row group) can merge with low bars standing on it: its line is the group's
    # bottom 16 px (the frame lines' thickness here), centred 8 px above the group's end
    groups = F.lines(ink, 0, 0.6)
    rows = [(a + b - 1) / 2.0 for a, b in groups[:-1] if b - a <= 20] + [groups[-1][1] - 8.5]
    cols = [(a + b - 1) / 2.0 for a, b in F.lines(ink, 1, 0.6) if b - a <= 20]
    grid_x = cols[1:-1]
    if len(grid_x) != len(x_labels):
        raise RuntimeError(f"x: {len(grid_x)} grid lines for {len(x_labels)} labels: {cols}")
    ys = sorted(rows[1:], reverse=True)
    if len(ys) != len(y_labels):
        raise RuntimeError(f"y: {len(ys)} lines for {len(y_labels)} labels: {rows}")
    x = F.Axis(grid_x, x_labels, "linear", "x")
    y = F.Axis(ys, y_labels, "linear", "y")
    return dict(x=x, y=y, box=(cols[0], rows[0], cols[-1], rows[-1]), ink=g < 190)


def bars(image, cal):
    x, y = cal["x"], cal["y"]
    c0, r0, c1, r1 = cal["box"]
    g = F.gray(image)
    dark = g < 100
    paper = g >= 240
    axis = int(round(r1))
    cand = [(s + e - 1) / 2.0 for s, e in F.runs(dark[axis - 25]) if 12 <= e - s < 40 and s > c0 + 3 and e < c1 - 3]
    w = float(np.median(np.diff(cand)))
    centres = []
    for a, b in zip(cand, cand[1:]):
        n = int(round((b - a) / w))
        if n >= 1 and abs((b - a) - n * w) < 0.3 * w:
            centres += [a + (i + 0.5) * (b - a) / n for i in range(n)]
    for side, e in ((-1, cand[0]), (1, cand[-1])):
        cc = e + side * w / 2
        if c0 < cc < c1 and np.any(~paper[axis - 30:axis - 20, int(cc) - 3:int(cc) + 4]):
            centres.append(cc)
    mis = max(x.mis, y.mis)
    out = []
    for cc in sorted(centres):
        cols = slice(int(cc) - 6, int(cc) + 7)
        is_dark = dark[:, cols].mean(axis=1) > 0.5
        is_paper = paper[:, cols].mean(axis=1) > 0.5
        j = axis - 1
        while j > 0 and is_dark[j]:
            j -= 1
        gap, top = 0, j
        while j > int(r0) and gap <= 4:
            gap = gap + 1 if is_paper[j] else 0
            if not is_paper[j]:
                top = j
            j -= 1
        runs = [(s + top, e + top) for s, e in F.runs(is_dark[top:axis]) if e - s >= 3]
        runs = [r for r in runs if r[1] < axis - 2]
        if not runs:
            continue
        s, e = runs[0]
        rc = (s + e - 1) / 2.0
        half = (e - s) / 2.0 + 2.0 + mis
        out.append({"x": x.value(cc), "y": y.value(rc), "lo": y.value(rc + half), "hi": y.value(rc - half),
                    "px": [cc, rc], "px_lo": rc - half, "px_hi": rc + half, "note": f"bar top outline rows {s}-{e - 1}"})
    return out


def marker(image, cal, series, part="centre"):
    b = bars(image, cal)
    top = int(min(d["px"][1] for d in b)) - 25
    return H.marker(image, cal, series, 1, (0, top), part)
