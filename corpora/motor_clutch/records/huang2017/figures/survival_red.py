"""Fig. S8 and S9, any one panel: the red line, survival of the model of best fit at the panel's load.
Lifetime labels 0, 20, 40, 60; decade labels 10^0 and 10^-2 (see _s8.py for the calibration)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _s8  # noqa: E402


def read(image, at):
    return _s8.read_red(image, at, [0, 20, 40, 60], [0, -2], "red")
