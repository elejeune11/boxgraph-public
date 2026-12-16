"""Fig. 9 (PDF p. 9): theoretical critical wavelength lambda_c (filled circles with black
outlines) against eta (a) or V (b), one colour per substrate stiffness K: dark red K = 0, blue
4.3e-5, orange 6.9e-4, dark green 3.5e-3, light blue 1.1e-2.

Calibration: (a) x ticks at 10^-5, 10^-3, 10^-1, 10^1, y ticks at 0.35, 0.2, 0.05 (the 0.5
label is level with the top frame and has no tick); (b) x ticks at 10^-7, 10^-5, 10^-3, 10^-1,
y ticks at 0.5, 0.35, 0.2, 0.05; log axes. Markers: the fill colour of one series, opened with a
9 px square; the legend (upper right) is blanked. Where circles of several series overlap
(the high eta or V end, where all series meet the scaling line), only the circle drawn on top
is whole; the others are read from their visible part with the interval of a whole marker's
half height, or not at all when nothing of them shows."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

PANELS = {
    "a": dict(x=[1e-5, 1e-3, 1e-1, 1e1], y=[0.05, 0.2, 0.35], legend=[(0.62, 0.0, 1.0, 0.56)]),
    "b": dict(x=[1e-7, 1e-5, 1e-3, 1e-1], y=[0.05, 0.2, 0.35, 0.5], legend=[(0.62, 0.0, 1.0, 0.56)]),
}


def read_series(image, panel, kind):
    p = PANELS[panel]
    cal = C.Cal(image, p["x"], p["y"], x_log=True, y_log=True, major_x=False, major_y=False)
    mask = C.blank(cal, C.inside(cal, C.color(image, kind)), p["legend"])
    return C.markers(image, cal, mask, min_area=400, opening=9, min_side=20)
