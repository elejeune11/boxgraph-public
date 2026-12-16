"""Fig. 7F (p. 11): fI curve 1 (filled up-triangles, upper segment). See _f7f.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _f7f as F  # noqa: E402


def read(image, at):
    return F.read_curve(image, at, 1)
