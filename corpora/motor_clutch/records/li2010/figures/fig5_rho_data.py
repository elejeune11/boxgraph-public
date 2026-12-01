"""Fig. 5: the black diamonds: measured traction stress, constitutively active Rho (data of [25], Fig. 4)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _li  # noqa: E402

# the printed tick labels matched in order to the major ticks found (x left to right, y bottom to top; the
# ticks at the axes' crossing are not counted); the curve's colour; for curves sharing a colour, the size
# range (px at 1200 dpi) of the connected pieces that make up this curve
CONFIG = {'x_labels': [5, 10, 15, 20, 25, 30], 'y_labels': [20, 40, 60, 80, 100, 120], 'colour': 'black', 'open_radius': 15, 'min_area': 300}


def read(image, at):
    return _li.read_markers(image, **CONFIG)
