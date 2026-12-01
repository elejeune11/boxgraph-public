"""Supp. Fig. S1A: the orange line (Alginate gel), strain against time.
Axes calibrated from the image (tick marks), matched to the printed labels
x [0, 1000, 2000], y [0, 10, 20, 30]. Method: _mk.read_curve (see _mk.py), traced in the segment(s) 3-285 s, 310-2100 s."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_curve(image, (254, 95, 0), [0, 1000, 2000], [0, 10, 20, 30], at, [[3, 285, 150], [310, 2100, 1700]], tol=60)
