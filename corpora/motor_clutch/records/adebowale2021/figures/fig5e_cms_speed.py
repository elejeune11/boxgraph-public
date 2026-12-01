"""Fig. 5e: CMS speed on fast substrate, control (0) and +Lat. A (1), solid median lines."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["2.5", "2.0", "1.5", "1.0", "0.5", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.scatter_medians(image, YLABELS, ncat=2)
