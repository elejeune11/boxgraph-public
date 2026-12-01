"""Fig. 4b: simulated actin flow rate against substrate k (log axis), the light pink series (Nm = 6500), mean ± s.e.m."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

XLABELS = ["1", "10", "100"]
YLABELS = ["120", "90", "60", "30", "0"]   # top to bottom
RGB = (213, 170, 200)   # the fill of this series' legend marker, as found in the plot


def read(image, at):
    return K.read_series(image, XLABELS, YLABELS, at, RGB, xscale="log10")
