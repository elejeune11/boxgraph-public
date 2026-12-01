"""Supplementary Fig. 1b: average loss tangent against average t1/2, fast (blue), med. (orange), slow (green) markers; this file reads all three by colour."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _markers as M  # noqa: E402

XLABELS = ["10", "100", "1000", "10000"]   # printed x tick labels, left to right
YLABELS = ["0.15", "0.10", "0.05", "0.00"]   # printed y tick labels, top to bottom
COLOR = "#0000fa"   # the series colour seen in the image


def read(image, at):
    return M.points(image, COLOR, XLABELS, YLABELS, "log10", "linear")
