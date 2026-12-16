"""Fig. 7 bottom (PDF p. 8): filled squares, flow-weighted mean path length (mm), left axis, against km (% of the optimized value).

Read by the shared code in _markers.py (frame and tick calibration, markers by shape).
Ticks matched to the printed labels: x 40, 50, ..., 160 (labels at 40, 60, ..., 160);
y left 0, 1, ..., 8 (labels at 0, 2, 4, 6, 8); right 0, 5, ..., 70 (labels at 0, 10, ..., 70).
"""
import importlib.util
from pathlib import Path

X = (40, 10, 13)
YL = (0, 1, 9)
YR = (0, 5, 15)


def read(image, at):
    spec = importlib.util.spec_from_file_location("pries2001_markers", Path(__file__).with_name("_markers.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_series(image, at, "square", "yl", X, YL, YR)
