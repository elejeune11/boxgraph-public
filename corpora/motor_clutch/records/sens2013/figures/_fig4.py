"""Fig. 4 (p. 5), bottom: F/(N f*) against Ea/k_b, r_on = 5, rendered at 1500 dpi.

x axis: tick marks labelled 1, 2, 3, and the y axis, which stands at the label "0";
y axis: tick marks labelled 0.4 and 0.8 (the only two). A tick is a stroke of the common
tick length (the dashed line at 0.8 also touches the y axis and is longer). With two y marks
the y misfit cannot be measured: the note gives, as a check, where the fit puts y = 0
against the x axis row (the curves start at the origin).
Line colours from the crop's colour histogram: purple-red v0 = v*, olive v0 = 5v*, blue
v0 = v*/5 (labels at the right ends of the lines).
"""
import importlib.util
import os

import numpy as np

_spec = importlib.util.spec_from_file_location("sens2013_sens", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

RED = (152, 56, 120)
OLIVE = (152, 136, 56)
BLUE = (56, 56, 152)


def setup(img):
    ax = S.axes(img)
    tx = S.ticks_x(img, ax)
    ty = S.ticks_y(img, ax)
    L = float(np.median([n for _, n in tx + ty]))
    xs = S.regular([p for p, n in tx if abs(n - L) <= 0.15 * L])
    ys = sorted([p for p, n in ty if abs(n - L) <= 0.15 * L], reverse=True)
    xax = S.Axis([(ax["col"], 0.0)] + list(zip(xs[:3], [1.0, 2.0, 3.0])))
    yax = S.Axis(list(zip(ys[:2], [0.4, 0.8])))
    check = f"fit puts y = 0 at row {yax.pixel(0.0):.1f}, x axis at row {ax['row']:.1f}"
    return ax, xax, yax, check


def curve(img, at, rgb, start_x, note):
    ax, xax, yax, check = setup(img)
    m = S.color_mask(img, rgb, 50.0)
    rmin, rmax = int(ax["ytop"]), int(ax["row_top"]) - 45
    cmin, cmax = int(ax["col_right"]) + 3, int(ax["xmax"])
    c0 = int(round(xax.pixel(start_x)))
    runs = S.column_runs(m, c0, rmin, rmax)
    path = S.trace(m, c0, runs[0][0], cmin, cmax, rmin, rmax, max_gap=20)
    return S.read_path(path, xax, yax, at, f"{note}; {check}")


def dashed(img, at):
    """The horizontal dashed black line: the row band where dark pixels, over the plot's
    width, are densest (clear of the axis line itself)."""
    ax, xax, yax, check = setup(img)
    d = S.dark(img)
    c0, c1 = int(ax["col_right"]) + 60, int(xax.pixel(3.0))
    counts = d[: int(ax["row_top"]) - 60, c0:c1].sum(axis=1).astype(float)
    r_peak = int(np.argmax(counts))
    band = [r for r in range(r_peak - 15, r_peak + 16) if counts[r] > 0.5 * counts[r_peak]]
    w = counts[band]
    cen = float(np.sum((np.array(band) + 0.5) * w) / np.sum(w))
    half = (band[-1] - band[0] + 1) / 2.0
    err = max(1.0, 0.5 * half) + 0.5
    y, a, b = yax.value(cen), yax.value(cen + err), yax.value(cen - err)
    note = (f"dashed line: row band {band[0]}-{band[-1]}; x {xax.n} marks misfit {xax.misfit:.2f} px; "
            f"y {yax.n} marks (misfit not measurable); {check}")
    return [{"x": x, "y": float(y), "lo": float(min(a, b)), "hi": float(max(a, b)),
             "px": [float(xax.pixel(x)), cen], "px_lo": cen - err, "px_hi": cen + err, "note": note} for x in at]
