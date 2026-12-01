"""Fig. 1b: representative stress-relaxation test, normalized stress against time, medium-relaxing IPN (orange)
(a band of overlapping markers); read at the requested times."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _markers as M  # noqa: E402

XLABELS = ["1", "100", "10000"]           # printed 1, 100, 10,000, left to right
YLABELS = ["1.5", "1.0", "0.5", "0"]      # top to bottom
COLOR = "#f07800"   # the series colour seen in the image


def read(image, at):
    return M.curve(image, COLOR, XLABELS, YLABELS, at, "log10", "linear")
