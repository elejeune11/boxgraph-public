"""Fig. S11: the dark green curve, mean lifetime of the two-bound-state model fitted to single-step T12
vinculin events (Table S1)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig2  # noqa: E402

Y = [2, 4, 6, 8, 10, 12]
X = list(range(-22, 23, 2))


def read(image, at):
    return _fig2.read_curve(image, at, Y, X, "darkgreen")
