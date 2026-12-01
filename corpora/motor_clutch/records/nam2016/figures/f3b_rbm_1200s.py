"""Fig. 3B: the blue filled squares (1200s), with their error bars.
Axes calibrated from the image (x axis from its tick marks, y axis from its tick marks), matched to the printed labels
x [0, 20, 40, 60, 80, 100], y [0, 0.2, 0.4, 0.6, 0.8, 1.0]. Method: _mk.read_at (see _mk.py)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_at(image, at=at, rgb=(0, 39, 191), xvals=[0, 20, 40, 60, 80, 100], yvals=[0, 0.2, 0.4, 0.6, 0.8, 1.0], error_bars=True, legend_above=0.75)
