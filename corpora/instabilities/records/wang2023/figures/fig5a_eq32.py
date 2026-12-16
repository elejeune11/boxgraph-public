"""Fig. 5(a) (PDF p. 7): t_c against eta from Eq. (32), the solid black line (the red dashed
scaling line is drawn on top of it and coincides with it; the curve mask takes black or red, so
the interval covers both). Log axes: x ticks 10^-5 .. 10^0 (all six, the last one is short
because it sits near the right frame), y ticks 10^1 and 10^2. The legend (upper left) is
blanked. Read away from the blue Num dots."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

LEGEND = [(0.0, 0.0, 0.40, 0.36)]


def read(image, at):
    cal = C.Cal(image, [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1e0], [10, 100], x_log=True, y_log=True, major_x=False)
    mask = C.color(image, "black") | C.color(image, "red")
    return C.curve(image, cal, at, mask, exclude=LEGEND, min_run=8)
