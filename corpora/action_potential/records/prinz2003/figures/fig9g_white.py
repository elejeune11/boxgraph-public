"""Fig. 9G (p. 14): white discs: candidates after the duty cycle and PRC criteria. See _f9circ.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _f9circ as F  # noqa: E402


def read(image, at):
    return F.read_circles(image, at, 100, "inner")
