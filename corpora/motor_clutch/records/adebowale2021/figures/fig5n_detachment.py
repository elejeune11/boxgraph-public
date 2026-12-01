"""Fig. 5n: measured probability of cell detachment, filled bars 0 fast (blue) and 1 slow (green),
black error bars (95% confidence interval)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bars as B  # noqa: E402

YLABELS = ["0.5", "0.4", "0.3", "0.2", "0.1", "0"]   # top to bottom


def read(image, at):
    return B.filled_bars(image, ["#1f3fff", "#0f8a0f"], YLABELS)
