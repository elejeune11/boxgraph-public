"""Fig. 1j: MDA-MB-231 speed on fast (0) and slow (1) IPNs, dashed median lines of the violins."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["5", "4", "3", "2", "1", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.violin_medians(image, YLABELS, ncat=2)
