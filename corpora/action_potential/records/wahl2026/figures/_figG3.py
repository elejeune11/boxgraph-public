"""Fig. G-3 (page 30), panels b and c: one run of the LLM-free experiment.

(b) proportion of the target model and (c) effective sample size per iteration, a navy
line with round markers. Calibration: the axis lines and tick marks are found in the
image; the x ticks are matched to the printed labels 0.0, 2.5, ..., 20.0 and the y ticks
to 0.75, 0.50, 0.25, 0.00 (b) or 50, 0 (c), top to bottom. The marker colour is the
most frequent strongly blue colour in the crop; the marker radius is the largest
distance-transform value of that colour (a marker is wider than the line).
(c) also has the black horizontal threshold line tau_ESS, read as the centre of the
black run in the columns where nothing else is drawn.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_wahl", Path(__file__).with_name("_wahl.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)

X_LABELS = [0.0, 2.5, 5.0, 7.5, 10.0, 12.5, 15.0, 17.5, 20.0]


def _navy(image):
    px = image.reshape(-1, 3).astype(int)
    blue = px[(px[:, 2] > 100) & (px[:, 0] < 40) & (px[:, 1] < 40)]
    vals, cnt = np.unique(blue, axis=0, return_counts=True)
    return tuple(int(v) for v in vals[np.argmax(cnt)])


def calibrate(image, y_labels):
    d = W.dark_mask(image)
    xa, ya = W.x_axis(d), W.y_axis(d)
    xax = W.axis_from(W.x_ticks(d, xa, max_len=120), X_LABELS)
    yax = W.axis_from(W.y_ticks(d, ya, max_len=120), y_labels)
    return xax, yax


def read_markers(image, at, y_labels):
    from scipy.ndimage import distance_transform_edt

    xax, yax = calibrate(image, y_labels)
    rgb = _navy(image)
    m = W.color_mask(image, rgb, 60)
    R = float(distance_transform_edt(m).max())
    return W.read_disk_markers(image, xax, yax, at, rgb, R, [], tol=60)


def read_b(image, at):
    return read_markers(image, at, [0.75, 0.50, 0.25, 0.00])


def read_c(image, at):
    return read_markers(image, at, [50, 0])


def read_threshold(image, at):
    """The black horizontal line tau_ESS, at the x positions `at`."""
    xax, yax = calibrate(image, [50, 0])
    d = W.dark_mask(image)
    navy = W.color_mask(image, _navy(image), 60)
    xa = W.x_axis(d)
    mis = W.misfit_value(yax)
    out = []
    for x in at:
        c = int(xax.to_pixel(x))
        col = d[: xa[0] - 5, c] & ~navy[: xa[0] - 5, c]
        runs = [r for r in W._runs(col) if 5 <= r[1] - r[0] <= 40 and r[1] < len(col)]  # not the axis line
        if not runs:
            out.append({"x": x, "y": None, "note": "no black line in this column"})
            continue
        # the black run nearest to the threshold line's row elsewhere: the longest horizontal one
        best = max(runs, key=lambda r: d[(r[0] + r[1]) // 2, max(c - 300, 0): c + 300].sum())
        r = (best[0] + best[1]) / 2
        y = yax.to_value(r)
        half = (best[1] - best[0]) / 2 * abs(yax.b)
        out.append({"x": x, "y": y, "lo": y - half - mis, "hi": y + half + mis, "px": [c + 0.5, r],
                    "px_lo": best[0], "px_hi": best[1], "note": "centre of the black threshold line; interval its thickness"})
    return out
