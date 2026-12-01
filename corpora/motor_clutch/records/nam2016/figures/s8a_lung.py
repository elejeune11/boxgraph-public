"""Supp. Fig. S8A: the purple line (Lung), strain against time.
Axes calibrated from the image (tick marks), matched to the printed labels
x [0, 200, 400], y [0, 10, 20, 30, 40]. Method: _mk.read_curve (see _mk.py), traced in the segment(s) 2-400 s."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_curve(image, (117, 5, 153), [0, 200, 400], [0, 10, 20, 30, 40], at, [[2, 400, 100]], tol=60)
