"""Fig. 7C (p. 11), Hypoxic tissue fraction: the filled circles: variable HD (with phase separation) with metabolic flow regulation.
Axis labels matched: x 0 to 10 in steps of 2; y [0.00, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16] (the labelled ticks, bottom up).
Markers found and classed in _fig7.py."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _fig7 as F  # noqa: E402

YL = [0.00, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16]


def read(image, at):
    return F.read_series(image, at, "filled", YL)
