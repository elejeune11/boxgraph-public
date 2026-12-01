"""Fig. 2A: the red curve, mean T12 vinculin lifetime predicted by the two-bound-state model of best fit."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig2  # noqa: E402

Y = [2, 4, 6, 8, 10, 12]
X = list(range(-20, 21, 2))


def read(image, at):
    return _fig2.read_curve(image, at, Y, X, "red", with_inset=True)
