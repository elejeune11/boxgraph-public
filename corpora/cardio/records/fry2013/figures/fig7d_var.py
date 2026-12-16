"""Fig. 7D (p. 11), Median tissue PO2 (mmHg): the filled circles: variable HD (with phase separation) with metabolic flow regulation.
Axis labels matched: x 0 to 10 in steps of 2; y [10, 20, 30, 40, 50] (the labelled ticks, bottom up).
Markers found and classed in _fig7.py."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _fig7 as F  # noqa: E402

YL = [10, 20, 30, 40, 50]


def read(image, at):
    return F.read_series(image, at, "filled", YL)
