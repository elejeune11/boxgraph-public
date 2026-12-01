"""Fig. 2B: the red curve, mean Vt lifetime predicted by the two-bound-state model of best fit."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig2  # noqa: E402

Y = [2, 4, 6, 8, 10]
X = list(range(-20, 21, 2))


def read(image, at):
    return _fig2.read_curve(image, at, Y, X, "red")
