"""Fig. 3(a) (PDF p. 6): average deflection profile zeta (mm) against r (mm), the red line.
Calibration: x ticks found at 5, 10, 15 (0 and 20 are on the frame), y ticks at -1, -2, -3, -4
(0 and -5 sit at the top and bottom of the plot and have no tick found)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)


def read(image, at):
    cal = C.Cal(image, [5, 10, 15], [-1, -2, -3, -4], major_x=False)
    return C.curve(image, cal, at, C.color(image, "red"), min_run=3)
