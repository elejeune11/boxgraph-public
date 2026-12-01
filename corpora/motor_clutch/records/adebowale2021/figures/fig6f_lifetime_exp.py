"""Fig. 6f: measured filopodia lifetime, median lines of the fast (0) and slow (1) columns."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

YLABELS = ["40", "30", "20", "10", "0"]   # top to bottom


def read(image, at):
    return C.medians(image, YLABELS)
