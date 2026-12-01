"""Fig. 4e: maximum traction stress on 2-kPa (0) and 40-kPa (1) elastic PA, dashed median lines of the violins."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["400", "300", "200", "100", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.violin_medians(image, YLABELS, ncat=2)
