"""Fig. 4b (top): number of peripheral paxillin adhesions per cell on fast (0), slow (1) and glass (2), solid median lines."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["100", "80", "60", "40", "20", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.scatter_medians(image, YLABELS, ncat=3, contiguous=True)
