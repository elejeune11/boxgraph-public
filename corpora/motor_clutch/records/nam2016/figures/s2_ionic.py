"""Supp. Fig. S2: the blue line (ionically crosslinked alginate), strain against time.
Axes calibrated from the image (tick marks), matched to the printed labels
x [0, 3000, 6000, 9000], y [0, 10, 20, 30]. Method: _mk.read_curve (see _mk.py), traced in the segment(s) 10-3450 s, 3700-10000 s."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_curve(image, (0, 0, 191), [0, 3000, 6000, 9000], [0, 10, 20, 30], at, [[10, 3450, 2500], [3700, 10000, 8000]], tol=60)
