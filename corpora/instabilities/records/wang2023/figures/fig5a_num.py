"""Fig. 5(a) (PDF p. 7): t_c against eta from the numerical simulations, the blue dots ("Num").
Calibration as fig5a_eq32. The legend dot (upper left) is left out."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

LEGEND = [(0.0, 0.0, 0.40, 0.36)]


def read(image, at):
    cal = C.Cal(image, [1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1e0], [10, 100], x_log=True, y_log=True, major_x=False)
    return C.markers(image, cal, C.color(image, "blue_marker"), exclude=LEGEND, min_area=500)
