"""Supplementary Fig. 1c: normalized storage modulus against frequency, elastic (open red diamonds)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _markers as M  # noqa: E402

XLABELS = ["0.0001", "0.001", "0.01", "0.1", "1"]   # printed x tick labels, left to right
YLABELS = ["1.0", "0.8", "0.6", "0.4", "0.2", "0.0"]   # printed y tick labels, top to bottom
COLOR = "#ff0000"   # the series colour seen in the image


def read(image, at):
    return M.points(image, COLOR, XLABELS, YLABELS, "log10", "linear")
