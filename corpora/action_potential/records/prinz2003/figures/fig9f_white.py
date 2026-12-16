"""Fig. 9F (p. 14): white discs: candidates after the burst duration was also required to be 0.5-0.75 s. See _f9circ.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _f9circ as F  # noqa: E402


def read(image, at):
    return F.read_circles(image, at, 10000, "inner")
