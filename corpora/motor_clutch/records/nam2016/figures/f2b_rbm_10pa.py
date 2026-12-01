"""Fig. 2B: the red filled circles (10Pa), drawn under the blue squares where they overlap.
Axes calibrated from the image (log10 x axis from its major tick marks, y axis from its tick marks), matched to the printed labels
x [10, 100, 1000, 10000], y [0, 0.2, 0.4, 0.6, 0.8, 1.0]. Method: _mk.read_series (see _mk.py)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_series(image, at=at, rgb=(255, 0, 0), xvals=[10, 100, 1000, 10000], yvals=[0, 0.2, 0.4, 0.6, 0.8, 1.0], snap=1.25, cover=[(0, 39, 191)], xlog=True, xdepth=50, legend_above=0.75)
