"""Fig. 1: the black data points (Kong et al. measurements), lifetime t(s) against f (pN).

Axes from the image: x major ticks labelled 10, 20, ..., 60 (pN); y major ticks labelled
0.5, 1.0, ..., 3.0 (s). The points are the solid discs left by an opening of the black
ink; no error bars are drawn.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("novikova2013_axes", os.path.join(os.path.dirname(__file__), "_axes.py"))
A = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(A)


def read(image, at):
    d = A.dark(image)
    ax = A.axis_lines(d)
    xax, _ = A.calibrate(d, ax, "x", 10.0, 10.0)
    yax, _ = A.calibrate(d, ax, "y", 0.5, 0.5)
    disc = A.blobs(d, 40)
    pts = A.marker_points(xax, yax, disc, 300)
    for p in pts:
        p.pop("_rows", None)
    return pts
