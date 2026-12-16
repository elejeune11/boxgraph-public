"""Fig. 7D (p. 11): the tonically active segments. See _f7d.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _f7d as F  # noqa: E402


def read(image, at):
    return F.read_type(image, at, "tonic")
