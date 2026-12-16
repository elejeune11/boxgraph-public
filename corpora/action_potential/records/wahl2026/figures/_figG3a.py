"""Fig. G-3(a) (page 30): heat map of log normalized resampling weights (averaged over
five seeds), target model (rows, 0 at the top) against candidate model (columns).

Calibration, all from the image:
- cell positions: the heat map's left and bottom axis lines carry tick marks at the
  cell centres, matched to the printed labels 0, 5, 10, 15 (rows top to bottom,
  columns left to right);
- colour scale: the colour bar is the box right of the heat map; its right border
  carries tick marks matched to the printed labels 0e+00, -2e+04, ..., -1e+05 (top to
  bottom). The bar's colours are sampled down its centre column.
A cell's colour is the median over the central half of the cell; its value is that of
the colour-bar row with the nearest colour, and the interval spans the bar rows whose
colour is within 4 units (RGB distance) of the best match, widened by the tick misfit.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_wahl", Path(__file__).with_name("_wahl.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)


def _long_cols(d, frac=0.6):
    H = d.shape[0]
    out = []
    for c in range(d.shape[1]):
        s, e = W._longest(d[:, c])
        if e - s >= frac * H * 0.7:
            out.append((c, s, e))
    return out


def calibrate(image):
    d = image.max(axis=2) < 80  # black ink only: the darkest heat-map blue has a blue channel above 100
    xa = W.x_axis(d)
    ya = W.y_axis(d)
    cols = W.x_ticks(d, xa, max_len=40)
    rows = W.y_ticks(d, ya, max_len=40)
    xax = W.axis_from(cols, [0, 5, 10, 15])
    yax = W.axis_from(rows, [0, 5, 10, 15])
    # colour bar: long vertical dark lines right of the heat map
    right_of = xa[3] + 5
    lc = [c for c in _long_cols(d[:, right_of:]) if True]
    bar_cols = sorted(c + right_of for c, _, _ in lc)
    groups = W._group(bar_cols)  # left border, right border (centres)
    left_b = [c for c in bar_cols if abs(c + 0.5 - groups[0]) < 15]
    right_b = [c for c in bar_cols if abs(c + 0.5 - groups[-1]) < 15]
    s, e = W._longest(d[:, right_b[0]])
    bar_axis = (min(right_b), max(right_b), 0, d.shape[0] - 1)
    ticks = W.y_ticks(d, bar_axis, max_len=40, side="right")
    # the outer frame's top and bottom borders lie at the run ends; keep inner ticks
    vax = W.axis_from(ticks, [0, -2e4, -4e4, -6e4, -8e4, -1e5])
    mid = int((max(left_b) + min(right_b)) / 2)
    # bar interior rows: between the frame's top and bottom borders
    colc = d[:, mid].copy()
    r_top = s
    while colc[r_top]:
        r_top += 1
    r_bot = r_top
    while not colc[r_bot + 1]:  # down to the frame's bottom border
        r_bot += 1
    bar_rows = np.arange(r_top + 3, r_bot - 2)
    bar_rgb = image[bar_rows, mid - 3: mid + 4].astype(float).mean(axis=1)
    return xax, yax, vax, bar_rows, bar_rgb


def _value(image, cx, cy, half, vax, bar_rows, bar_rgb):
    patch = image[int(cy - half): int(cy + half), int(cx - half): int(cx + half)].reshape(-1, 3).astype(float)
    rgb = np.median(patch, axis=0)
    dist = np.sqrt(((bar_rgb - rgb) ** 2).sum(axis=1))
    i = int(np.argmin(dist))
    ok = np.flatnonzero(dist <= dist[i] + 4.0)
    rows = bar_rows[ok]
    mis = W.misfit_value(vax)
    v = vax.to_value(bar_rows[i] + 0.5)
    lo = min(vax.to_value(rows.min()), vax.to_value(rows.max() + 1)) - mis
    hi = max(vax.to_value(rows.min()), vax.to_value(rows.max() + 1)) + mis
    # a colour matching the first or last sampled bar rows may lie under the bar's frame:
    # extend the interval to the frame's tick (the scale's end label)
    ends = [p for p, _ in vax.marks]
    if ok.min() <= 2:
        e = vax.to_value(min(ends, key=lambda p: abs(p - bar_rows[0])))
        lo, hi = min(lo, e), max(hi, e)
    if ok.max() >= len(bar_rows) - 3:
        e = vax.to_value(bar_rows[-1] + 8)
        lo, hi = min(lo, e), max(hi, e)
    return v, min(lo, v), max(hi, v), dist[i]


def read_row(image, at, target):
    """Row `target` of the heat map, at the candidate indices `at`."""
    xax, yax, vax, bar_rows, bar_rgb = calibrate(image)
    cy = yax.to_pixel(target)
    half = abs(xax.to_pixel(1) - xax.to_pixel(0)) / 4
    out = []
    for c in at:
        cx = xax.to_pixel(c)
        v, lo, hi, dmin = _value(image, cx, cy, half, vax, bar_rows, bar_rgb)
        out.append({"x": c, "y": v, "lo": lo, "hi": hi, "px": [cx, cy],
                    "note": f"cell colour matched to the colour bar (RGB distance {dmin:.1f})"})
    return out


def read_col(image, at, candidate):
    """Column `candidate` of the heat map, at the target indices `at`."""
    xax, yax, vax, bar_rows, bar_rgb = calibrate(image)
    cx = xax.to_pixel(candidate)
    half = abs(xax.to_pixel(1) - xax.to_pixel(0)) / 4
    out = []
    for t in at:
        cy = yax.to_pixel(t)
        v, lo, hi, dmin = _value(image, cx, cy, half, vax, bar_rows, bar_rgb)
        out.append({"x": t, "y": v, "lo": lo, "hi": hi, "px": [cx, cy],
                    "note": f"cell colour matched to the colour bar (RGB distance {dmin:.1f})"})
    return out
