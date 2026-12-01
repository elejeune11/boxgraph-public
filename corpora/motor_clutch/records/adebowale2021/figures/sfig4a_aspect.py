"""Supplementary Fig. 4a: CMS cell aspect ratio on fast (0) and slow (1) substrates, solid median lines."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["8.0", "6.0", "4.0", "2.0", "0.0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.scatter_medians(image, YLABELS, ncat=2)
