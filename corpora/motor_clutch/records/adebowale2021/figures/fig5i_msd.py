"""Fig. 5i: simulated MSD against tau_s, pink circles with s.e.m. bars (the connecting line is removed by the opening), log-log."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _markers as M  # noqa: E402

XLABELS = ["0.1", "1", "10", "100", "1000", "10000"]   # printed x tick labels, left to right
YLABELS = ["100", "10", "1", "0.1"]   # printed y tick labels, top to bottom
COLOR = "#fa1e96"   # the series colour seen in the image


def read(image, at):
    return M.points(image, COLOR, XLABELS, YLABELS, "log10", "log10", open_px=8, bars=True)
