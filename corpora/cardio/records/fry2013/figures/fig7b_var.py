"""Fig. 7B (p. 11), Relative number of flowing vessels: the filled circles: variable HD (with phase separation) with metabolic flow regulation.
Axis labels matched: x 0 to 10 in steps of 2; y [0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.20] (the labelled ticks, bottom up).
Markers found and classed in _fig7.py."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _fig7 as F  # noqa: E402

YL = [0.90, 0.95, 1.00, 1.05, 1.10, 1.15, 1.20]


def read(image, at):
    return F.read_series(image, at, "filled", YL)
