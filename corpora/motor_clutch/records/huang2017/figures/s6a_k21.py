"""Fig. S6A: k21 (purple), T12 vinculin."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _s6  # noqa: E402


def read(image, at):
    return _s6.read_curve(image, at, [5, 10, 15, 20, 25, 30, 35, 40], "purple", with_inset=True)
