"""Fig. 6 D: red open squares on the solid line: intermediate-lived fraction, kmol < 0.5 pN/nm"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12  # noqa: E402

# printed tick labels matched in order to the major ticks found (left to right, bottom to top)
CONFIG = {'xlabels': [0, 5, 10, 15, 20, 25], 'ylabels': [0.2, 0.4, 0.6, 0.8, 1.0], 'colour': 'red', 'kind': 'open', 'size': 86, 'shape': 'square', 'window_px': 35}


def read(image, at):
    return _c12.marker_panel(image, at, **CONFIG)
