"""Fig. 1f: HT-1080 speed on fast (0), medium (1) and slow (2) IPNs, dashed median lines of the violins."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["3", "2", "1", "0"]   # top to bottom


def read(image, at):
    return V.violin_medians(image, YLABELS, ncat=3)
