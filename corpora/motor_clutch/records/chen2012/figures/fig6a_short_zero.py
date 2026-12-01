"""Fig. 6 A: blue filled circle at zero force: short-lived state (kmol > 0.5 pN/nm, drawn over kmol < 0.5)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12  # noqa: E402

# printed tick labels matched in order to the major ticks found (left to right, bottom to top)
CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [0.1, 1, 10, 100, 1000], 'yscale': 'log10', 'colour': 'blue', 'kind': 'filled', 'window_px': 35}


def read(image, at):
    return _c12.marker_panel(image, at, **CONFIG)
