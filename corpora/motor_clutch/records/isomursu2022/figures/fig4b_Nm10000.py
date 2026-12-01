"""Fig. 4b: simulated actin flow rate against substrate k (log axis), the dark grey-purple series (Nm = 10000), mean ± s.e.m."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

XLABELS = ["1", "10", "100"]
YLABELS = ["120", "90", "60", "30", "0"]   # top to bottom
RGB = (105, 82, 100)   # the fill of this series' legend marker, as found in the plot


def read(image, at):
    return K.read_series(image, XLABELS, YLABELS, at, RGB, xscale="log10")
