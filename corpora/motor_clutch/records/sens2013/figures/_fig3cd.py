"""Fig. 3(c) and 3(d) (p. 4), rendered at 1800 dpi.

3(c): x axis major ticks labelled 5, 10, 15, 20 (k_off^0 t); y axis major ticks labelled 0.2,
0.4, 0.6, 0.8 from the bottom. Purple-red: the stable trace; blue: the unstable trace and,
dashed, its average.
3(d): x axis major ticks labelled 50, 100, 150, 200, 250 (v0/v_beta; the first major tick
right of the y axis is "50"); y axis major ticks labelled 0.2, 0.4, 0.6, 0.8 from the bottom.
Black: K/(N k_b) = 0.08; red: K/(N k_b) = 0.05 (legend); thin blue: the stationary law Eq. 2
(drawn under both); large dots of each colour mark the stick-slip range.
Colours from the crops' colour histograms.
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("sens2013_sens", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

RED = (245, 10, 10)          # 3(d), K/(N k_b) = 0.05
BLUE = (56, 56, 152)         # 3(c) unstable trace and its mean; 3(d) Eq. 2
PURPLE = (152, 56, 120)      # 3(c) stable trace
DOT_R = 15                   # opening radius: removes the lines (<= 12 px thick), keeps the dots (~66 px)


def setup(img, panel):
    if panel == "3c":
        return S.calibrate(img, [5.0, 10.0, 15.0, 20.0], [0.2, 0.4, 0.6, 0.8], major_len=22)
    return S.calibrate(img, [50.0, 100.0, 150.0, 200.0, 250.0], [0.2, 0.4, 0.6, 0.8], major_len=22)


def mask(img, which):
    if which == "black":
        return S.dark(img)
    rgb = {"red": RED, "blue": BLUE, "purple": PURPLE}[which]
    return S.color_mask(img, rgb, 80.0 if which == "red" else 50.0)


def curve(img, at, panel, which, start_x, note, pick="nearest", near_y=None):
    """One segment of a line, traced from x = start_x; the dots are cut out of the line's
    mask, so a segment ends at a dot. The starting run is the one nearest near_y (if given),
    otherwise the lowest one."""
    ax, xax, yax = setup(img, panel)
    m = mask(img, which)
    dots = S.opened(m, DOT_R)
    m = m & ~S.ndimage.binary_dilation(dots, iterations=4)
    rmin, rmax = int(ax["ytop"]) + 2, int(ax["row_top"]) - 30
    cmin, cmax = int(ax["col_right"]) + 3, int(ax["xmax"])
    c0 = int(round(xax.pixel(start_x)))
    runs = S.column_runs(m, c0, rmin, rmax)
    if near_y is not None:
        r0 = min(runs, key=lambda r: abs(r[0] - yax.pixel(near_y)))[0]
    else:
        r0 = runs[-1][0]
    # gaps up to 20 px (another line drawn over this one) are bridged; a cut-out dot (~75 px) ends it
    path = S.trace(m, c0, r0, cmin, cmax, rmin, rmax, max_gap=20)
    return S.read_path(path, xax, yax, at, note)


def dots(img, which, note):
    ax, xax, yax = setup(img, "3d")
    m = S.opened(mask(img, which), DOT_R)
    r0, r1 = int(ax["ytop"]), int(ax["row_top"]) - 3
    c0, c1 = int(ax["col_right"]) + 3, int(ax["xmax"])
    bs = [b for b in S.blobs(m, (r0, r1, c0, c1)) if 2000 < b["area"] < 6000 and 0.8 < b["w"] / b["h"] < 1.25]
    return sorted((S.marker_reading(b, xax, yax, note) for b in bs), key=lambda r: r["x"])


def dashed_mean(img, at, note):
    """The horizontal dashed line of 3(c): among the rows of the blue mask, the band where
    blue pixels form many short horizontal pieces spread over the whole width (the dashes);
    the sawtooth adds only a few pixels per row. Read as one height, given at each x in at."""
    ax, xax, yax = setup(img, "3c")
    m = mask(img, "blue")
    c0, c1 = int(ax["col_right"]) + 40, int(ax["xmax"]) - 60
    counts = m[:, c0:c1].sum(axis=1).astype(float)
    r_peak = int(np.argmax(counts))
    band = [r for r in range(r_peak - 15, r_peak + 16) if counts[r] > 0.5 * counts[r_peak]]
    w = counts[band]
    cen = float(np.sum((np.array(band) + 0.5) * w) / np.sum(w))
    half = (band[-1] - band[0] + 1) / 2.0
    err = max(1.0, 0.5 * half) + max(yax.misfit, 0.5)
    y, a, b = yax.value(cen), yax.value(cen + err), yax.value(cen - err)
    base = (f"dashed line: row band {band[0]}-{band[-1]} ({int(counts[r_peak])} blue px in its densest row); "
            f"x {xax.n} marks misfit {xax.misfit:.2f} px; y {yax.n} marks misfit {yax.misfit:.2f} px; {note}")
    return [{"x": x, "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
             "px": [float(xax.pixel(x)), cen], "px_lo": cen - err, "px_hi": cen + err, "note": base} for x in at]
