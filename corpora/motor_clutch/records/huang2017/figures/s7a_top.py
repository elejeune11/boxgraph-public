"""Fig. S7A (top): red curve, lifetime of the hypothetical symmetric catch bond against force.
Ticks: force -16 ... 16 every 4 (all labelled); lifetime 2 ... 14 every 2 (2, 6, 10, 14 labelled, the
ticks between unlabelled)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mat  # noqa: E402


def read(image, at):
    return _mat.read_curve(image, at, list(range(-16, 17, 4)), list(range(2, 15, 2)), "red")
