"""Fig. 9F (p. 14): black discs: candidates after the period was required to be 1-2 s. See _f9circ.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _f9circ as F  # noqa: E402


def read(image, at):
    return F.read_circles(image, at, 10000, "outer")
