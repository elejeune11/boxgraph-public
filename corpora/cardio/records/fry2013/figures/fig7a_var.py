"""Fig. 7A (p. 11), Relative inflow rate: the filled circles: variable HD (with phase separation) with metabolic flow regulation.
Axis labels matched: x 0 to 10 in steps of 2; y [0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0] (the labelled ticks, bottom up).
Markers found and classed in _fig7.py."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _fig7 as F  # noqa: E402

YL = [0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0]


def read(image, at):
    return F.read_series(image, at, "filled", YL)
