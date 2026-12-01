"""Fig. 3(B): the solid line: Pb(x) at v0 = 2 nm/s."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _li  # noqa: E402

# the printed tick labels matched in order to the major ticks found (x left to right, y bottom to top; the
# ticks at the axes' crossing are not counted); the curve's colour; for curves sharing a colour, the size
# range (px at 1200 dpi) of the connected pieces that make up this curve
CONFIG = {'x_labels': [5, 10, 15], 'y_labels': [0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.14], 'x_origin': 0.0, 'x_step': 1.0, 'y_origin': 0.0, 'y_step': 0.005, 'colour': 'black', 'extent': [1500, 100000]}


def read(image, at):
    return _li.read_curve(image, at, **CONFIG)
