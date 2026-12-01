"""Supp. Fig. S6B, right (tTG-crosslinked, post-lysis): the red dashed line, the mean fiber orientation index at each distance from the cells.
Axes calibrated from the image: y ticks matched to 0.4-1.0, x ticks to 0-100 um.
Method: _f8.read_dashed (see _f8.py): saturated red pixels (not the blue traces, not the yellow line
of the random network), read within 3 um of each x."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_f8", Path(__file__).with_name("_f8.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_dashed(image, [0, 20, 40, 60, 80, 100], [0.4, 0.6, 0.8, 1.0], at, win=3.0)
