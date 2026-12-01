"""Fig. 6 F: purple open circles: calculated lifetime, kmol < 0.5 pN/nm"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12  # noqa: E402

# printed tick labels matched in order to the major ticks found (left to right, bottom to top)
CONFIG = {'xlabels': [0, 5, 10, 15, 20], 'ylabels': [1, 2, 3, 4], 'colour': 'purple', 'kind': 'open', 'ymajor': True, 'size': 96, 'window_px': 35}


def read(image, at):
    return _c12.marker_panel(image, at, **CONFIG)
