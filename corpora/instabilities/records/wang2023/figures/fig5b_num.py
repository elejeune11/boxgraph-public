"""Fig. 5(b) (PDF p. 7): t_c against V from the numerical simulations, the blue dots ("Num").
Calibration as fig5b_eq32. The legend dot (upper right) is left out."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)

LEGEND = [(0.55, 0.0, 1.0, 0.33)]


def read(image, at):
    cal = C.Cal(image, [1e-6, 1e-5, 1e-4, 1e-3, 1e-2], [10, 100, 1000], x_log=True, y_log=True, major_x=False)
    return C.markers(image, cal, C.color(image, "blue_marker"), exclude=LEGEND, min_area=500)
