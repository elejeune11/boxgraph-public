"""Fig. 1: the solid line (fit of Eq. 2 to the data of Kong et al.), lifetime t(s) against f (pN).

Axes from the image: x major ticks labelled 10, 20, ..., 60 (pN); y major ticks labelled
0.5, 1.0, ..., 3.0 (s). The black data points are removed (an opening finds the solid
discs) before the line is traced from the column at f = 25 pN.
"""
import importlib.util
import os

import numpy as np
from scipy import ndimage

_spec = importlib.util.spec_from_file_location("novikova2013_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def read(image, at):
    d = A.dark(image)
    ax = A.axis_lines(d)
    xax, _ = A.calibrate(d, ax, "x", 10.0, 10.0)
    yax, _ = A.calibrate(d, ax, "y", 0.5, 0.5)
    disc = A.blobs(d, 40)
    disc = ndimage.binary_dilation(disc, iterations=4)
    m = d & ~disc
    r_axis = ax["xrow"][0] - 30          # clear of the x axis and its ticks
    c_axis = ax["ycol"][1] + 30
    m[r_axis:, :] = False
    m[:, :c_axis] = False
    lw = A.line_width(m, c_axis, image.shape[1] - 50, 0, r_axis)
    c0 = int(round(xax.pixel(25.0)))
    runs = A.column_runs(m, c0, 0, r_axis)
    r0 = runs[0][0]
    path = A.trace(m, c0, r0, c_axis, image.shape[1] - 5, 0, r_axis)
    out = []
    for x in at:
        p = A.point(xax, yax, x, path, lw, f"line {lw:.0f} px")
        if p.get("px") and A.at_column(path, p["px"][0]) and disc[int(round(p["px"][1])), int(round(p["px"][0]))]:
            p["note"] = "under a data point: interpolated; " + p["note"]
        out.append(p)
    return out
