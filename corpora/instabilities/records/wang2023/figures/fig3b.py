"""Fig. 3(b) (PDF p. 6): curvature C (1/mm) of the average deflection profile against r (mm),
the red line. Calibration: x ticks found at 5, 10, 15; y ticks found at -0.05 and -0.10 (the
0.00 tick is hidden where the curve leaves the left frame, -0.15 is on the bottom frame)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("wang2023_common", Path(__file__).with_name("_common.py"))
C = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(C)


def read(image, at):
    cal = C.Cal(image, [5, 10, 15], [-0.05, -0.10], major_x=False)
    return C.curve(image, cal, at, C.color(image, "red"), min_run=3)
