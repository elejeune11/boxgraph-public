"""Fig. 5: the blue dotted line (bottom): model traction stress for kuA/(A kbA) = 4."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _li  # noqa: E402

# the printed tick labels matched in order to the major ticks found (x left to right, y bottom to top; the
# ticks at the axes' crossing are not counted); the curve's colour; for curves sharing a colour, the size
# range (px at 1200 dpi) of the connected pieces that make up this curve
CONFIG = {'x_labels': [5, 10, 15, 20, 25, 30], 'y_labels': [20, 40, 60, 80, 100, 120], 'colour': 'blue'}


def read(image, at):
    return _li.read_curve(image, at, **CONFIG)
