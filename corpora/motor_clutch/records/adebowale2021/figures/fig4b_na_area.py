"""Fig. 4b (bottom): peripheral nascent adhesion area on fast (0), slow (1) and glass (2), solid median lines."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["4", "3", "2", "1", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.scatter_medians(image, YLABELS, ncat=3)
