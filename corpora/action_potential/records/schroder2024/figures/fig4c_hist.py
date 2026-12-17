"""Fig. 4c: histogram of the c2st ranks for the six-component additive model (blue bars), bin by bin.
x is the bin centre, calibrated on the ticks 0.0, 0.5, 1.0; y (normalized frequency) on the ticks 5, 10."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402


def read(image, at):
    return L.read_hist(image, [5.0, 10.0], [0.0, 0.5, 1.0], [(31, 119, 180)], tol=40)
