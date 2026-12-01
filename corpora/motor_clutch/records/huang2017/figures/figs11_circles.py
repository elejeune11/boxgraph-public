"""Fig. S11: the green circles, mean lifetime of T12 vinculin single-step events in each 2-pN bin (area
proportional to the number of events; no error bars)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig2  # noqa: E402

Y = [2, 4, 6, 8, 10, 12]
X = list(range(-22, 23, 2))


def read(image, at):
    return _fig2.read_blobs(image, Y, X, "green")
