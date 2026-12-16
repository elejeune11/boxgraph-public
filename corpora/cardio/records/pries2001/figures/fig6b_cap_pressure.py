"""Fig. 6 bottom (PDF p. 8): open triangles, relative average capillary pressure, left axis, against kc (% of the optimized value).

Read by the shared code in _markers.py (frame and tick calibration, markers by shape).
Ticks matched to the printed labels: x 40, 50, ..., 160 (labels at 40, 60, ..., 160);
y left 0, 0.05, ..., 0.5 (labels at 0.0, 0.1, ..., 0.5); right 0, 2.5, ..., 25 (labels at 0, 5, ..., 25).
"""
import importlib.util
from pathlib import Path

X = (40, 10, 13)
YL = (0, 0.05, 11)
YR = (0, 2.5, 11)


def read(image, at):
    spec = importlib.util.spec_from_file_location("pries2001_markers", Path(__file__).with_name("_markers.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_series(image, at, "triangle", "yl", X, YL, YR)
