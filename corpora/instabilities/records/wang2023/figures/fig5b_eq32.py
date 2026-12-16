"""Fig. 5(b) (PDF p. 7): t_c against V from Eq. (32), the solid black line (the red dashed
scaling line coincides with it; the mask takes black or red, so the interval covers both).
Log axes: x ticks 10^-6 .. 10^-2, y ticks 10^1, 10^2, 10^3. The legend (upper right) is
blanked. Read between the blue Num dots."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

LEGEND = [(0.55, 0.0, 1.0, 0.33)]


def cal(image):
    return C.Cal(image, [1e-6, 1e-5, 1e-4, 1e-3, 1e-2], [10, 100, 1000], x_log=True, y_log=True, major_x=False)


def read(image, at):
    mask = C.color(image, "black") | C.color(image, "red")
    return C.curve(image, cal(image), at, mask, exclude=LEGEND, min_run=8)
