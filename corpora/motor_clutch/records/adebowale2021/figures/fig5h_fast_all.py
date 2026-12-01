"""Fig. 5h: simulated MSD, Fast series (blue circles; the fit line of the same colour is removed by the opening), log-log."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _markers as M  # noqa: E402

XLABELS = ["10", "100", "1000", "10000"]   # printed x tick labels, left to right
YLABELS = ["1000", "100", "10", "1", "0.1"]   # printed y tick labels, top to bottom
COLOR = "#0a3cfa"   # the series colour seen in the image


def read(image, at):
    return M.points(image, COLOR, XLABELS, YLABELS, "log10", "log10", open_px=6)
