"""Fig. 3c: number of protrusions of HT-1080 cells on fast (0) and slow (1) IPNs, solid median lines of the scatter."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["15", "12", "9", "6", "3", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.scatter_medians(image, YLABELS, ncat=2)
