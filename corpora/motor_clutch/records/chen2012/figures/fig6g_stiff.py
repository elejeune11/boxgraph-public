"""Fig. 6 G: purple open squares: calculated lifetime, kmol > 0.5 pN/nm"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12  # noqa: E402

# printed tick labels matched in order to the major ticks found (left to right, bottom to top)
CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [10, 20, 30, 40], 'colour': 'purple', 'kind': 'open', 'ymajor': True, 'size': 82, 'shape': 'square', 'window_px': 35}


def read(image, at):
    return _c12.marker_panel(image, at, **CONFIG)
