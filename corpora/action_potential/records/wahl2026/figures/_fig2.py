"""Fig. 2 (page 6): median proportion of the target model per iteration, five coloured
lines with round markers at the integer iterations.

Calibration: the axis lines and their tick marks are found in the image; the x ticks
are matched to the printed labels 0, 5, 10, 15, 20 and the y ticks to 0.8, 0.6, 0.4,
0.2, 0.0 (top to bottom). The marker radius (44 px at 1200 dpi) is measured from the
isolated marker at iteration 0 (the largest distance-transform value of the light blue
colour there). The legend lies below row 880 in columns 760-3700; markers are searched
above it except at iteration 0, which lies left of the legend.
"""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_wahl", Path(__file__).with_name("_wahl.py"))
W = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(W)

COLORS = {  # line and marker colours as drawn (the legend swatches)
    "t0": (204, 102, 119),
    "t4": (51, 34, 136),
    "t9": (221, 204, 119),
    "t14": (17, 119, 51),
    "t19": (136, 204, 238),
}


def calibrate(image):
    d = W.dark_mask(image)
    xa, ya = W.x_axis(d), W.y_axis(d)
    xax = W.axis_from(W.x_ticks(d, xa), [0, 5, 10, 15, 20])
    yax = W.axis_from(W.y_ticks(d, ya), [0.8, 0.6, 0.4, 0.2, 0.0])
    return xax, yax


def marker_radius(image, xax):
    from scipy.ndimage import distance_transform_edt

    m = W.color_mask(image, COLORS["t19"], 30)
    cx = int(round(xax.to_pixel(0)))
    return int(round(distance_transform_edt(m)[:, cx - 20: cx + 20].max()))


def read_target(image, at, key):
    xax, yax = calibrate(image)
    R = marker_radius(image, xax)
    legend_top = 880
    out = []
    for x in at:
        rows = None if x < 0.5 else (0, legend_top)
        others = [c for k, c in COLORS.items() if k != key]
        out += W.read_disk_markers(image, xax, yax, [x], COLORS[key], R, others, tol=30, rows=rows)
    return out
