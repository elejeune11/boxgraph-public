"""Fig. 2(A): the red dashed line: lifetime of the catch bond with one bound state and two pathways."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _li  # noqa: E402

# the printed tick labels matched in order to the major ticks found (x left to right, y bottom to top; the
# ticks at the axes' crossing are not counted); the curve's colour; for curves sharing a colour, the size
# range (px at 1200 dpi) of the connected pieces that make up this curve
CONFIG = {'x_labels': [20, 40, 60, 80, 100], 'y_labels': [5, 10, 15], 'colour': 'red'}


def read(image, at):
    return _li.read_curve(image, at, **CONFIG)
