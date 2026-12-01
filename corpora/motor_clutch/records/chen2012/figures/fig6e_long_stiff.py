"""Fig. 6 E: green filled diamonds on the solid line: long-lived fraction, kmol > 0.5 pN/nm"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12  # noqa: E402

# printed tick labels matched in order to the major ticks found (left to right, bottom to top)
CONFIG = {'xlabels': [10, 20, 30], 'ylabels': [0.2, 0.4, 0.6, 0.8, 1.0], 'colour': 'green', 'kind': 'filled', 'size': 60, 'window_px': 20}


def read(image, at):
    return _c12.marker_panel(image, at, **CONFIG)
