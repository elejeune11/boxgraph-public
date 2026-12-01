"""Fig. 2A: the blue circles, mean T12 vinculin binding lifetime in each 2-pN bin (area proportional to the
number of events; no error bars). The inset scheme is left out."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig2  # noqa: E402

Y = [2, 4, 6, 8, 10, 12]
X = list(range(-20, 21, 2))


def read(image, at):
    return _fig2.read_circles(image, Y, X, "blue", with_inset=True, r_min=5.0, min_fill=0.35)
