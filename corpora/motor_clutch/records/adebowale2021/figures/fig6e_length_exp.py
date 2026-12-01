"""Fig. 6e: measured maximum filopodia length, median lines of the fast (0) and slow (1) columns."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

YLABELS = ["10", "8", "6", "4", "2", "0"]   # top to bottom


def read(image, at):
    return C.medians(image, YLABELS)
