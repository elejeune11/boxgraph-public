"""Fig. S7B (top): red curve, lifetime of the hypothetical asymmetric slip bond against force.
Ticks: force -12 ... 12 every 4, but the -8 tick is covered by the start of the red curve, so the six
ticks found are -12, -4, 0, 4, 8, 12; lifetime 2 ... 14 every 2 (2, 6, 10, 14 labelled)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mat  # noqa: E402


def read(image, at):
    return _mat.read_curve(image, at, [-12, -4, 0, 4, 8, 12], list(range(2, 15, 2)), "red")
