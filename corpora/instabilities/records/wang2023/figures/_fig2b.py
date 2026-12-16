"""Fig. 2(b) (PDF p. 5): measured critical wavelength lambda_c (mm) at the sheet edge against
oil viscosity eta (Pa s), one colour per indentation rate: red 500, blue 250, green 125,
yellow 31.3 mm/min. Points joined by lines of the same colour.

Calibration: x ticks found at 200, 400, 600 (0 is on the left frame); y ticks at 1, 2, 3, 4.
Markers: the series colour, opened with a 41 px square (at 1200 dpi) so the joining lines
(about 20 px wide) go and the dots (about 80 px) stay; the legend (upper right) is blanked.
No error bars are drawn."""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

LEGEND = [(0.42, 0.0, 1.0, 0.37)]


def mask(image, kind):
    im = image.astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    if kind == "red":
        return (r > 180) & (g < 60) & (b < 60)
    if kind == "blue":
        return (b > 120) & (r < 70) & (g > 60) & (g < 125)
    if kind == "green":
        return (g > 140) & (r < 70) & (b > 60) & (b < 140)
    if kind == "yellow":
        return (r > 220) & (g > 160) & (g < 225) & (b < 70)
    return np.zeros(r.shape, bool)


def read_series(image, kind):
    cal = C.Cal(image, [200, 400, 600], [1, 2, 3, 4])
    m = C.blank(cal, C.inside(cal, mask(image, kind)), LEGEND)
    return C.markers(image, cal, m, min_area=1500, opening=41, min_side=40)
