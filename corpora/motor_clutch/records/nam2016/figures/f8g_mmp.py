"""Fig. 8G: the two bars (red CTL, orange MMP inhibition with GM6001) with their error bars.
Axes calibrated from the image: y ticks matched to 0.4-1.0, the two category ticks to 1-2; x is the
category number (1 CTL, 2 MMP). Method: _f8.read_bars (see _f8.py)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_f8", Path(__file__).with_name("_f8.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at):
    return F.read_bars(image, [(1, (247, 9, 13), 1.0), (2, (247, 106, 9), 2.0)], [1, 2], [0.4, 0.6, 0.8, 1.0])
