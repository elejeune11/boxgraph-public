"""Fig. 1e: measured MSD of HT-1080 cells on the medium-relaxing IPN (orange squares), log-log."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _markers as M  # noqa: E402

XLABELS = ["10", "100"]   # printed x tick labels, left to right
YLABELS = ["10000", "1000", "100", "10", "1"]   # printed y tick labels, top to bottom
COLOR = "#fa7d0a"   # the series colour seen in the image


def read(image, at):
    return M.points(image, COLOR, XLABELS, YLABELS, "log10", "log10")
