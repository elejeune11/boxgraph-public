"""Supp. Fig. S8B: the two bars of the Heart group (blue: Day 250, red: Day 17, as in the legend).
Axes calibrated from the image: y from its tick marks, labels 0.0-1.0; the four category ticks are
matched to 1-4 and this is group 2. Method: _mk.read_bar_group (see _mk.py). x is the mouse age
the legend gives each colour."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_bar_group(image, 2, [((0, 0, 191), 250.0), ((254, 0, 0), 17.0)], [1, 2, 3, 4],
                            [0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
