"""Fig. 2d: HT-1080 spreading area on fast (0), med. (1), slow (2), elastic 2-kPa (3), 40-kPa elastic (4) and glass (5), dashed median lines."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _violin as V  # noqa: E402

YLABELS = ["2500", "2000", "1500", "1000", "500", "0"]   # printed tick labels, top to bottom


def read(image, at):
    return V.violin_medians(image, YLABELS, ncat=6)
