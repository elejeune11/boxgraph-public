"""Fig. 3d: percentage of HT-1080 cells with multiple protrusions, Ctrl (0), -fascin (1), -formin (2), dashed median lines of the violins."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["100", "80", "60", "40", "20", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.violin_medians(image, YLABELS, ncat=3)
