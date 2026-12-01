"""Fig. 1h: HT-1080 speed on 2-kPa elastic (0), 40-kPa elastic (1) PA and glass (2), dashed median lines of the violins."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["3", "2", "1", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.violin_medians(image, YLABELS, ncat=3)
