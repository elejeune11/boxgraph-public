"""Fig. 10 (p. 15): similarity matrix row 9. See _f10.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _f10 as F  # noqa: E402


def read(image, at):
    return F.read_row(image, at, 9)
