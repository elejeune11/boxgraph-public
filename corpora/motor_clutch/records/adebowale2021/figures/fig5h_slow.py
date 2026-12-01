"""Fig. 5h, Slow (green triangles): MSD at the shortest delay time."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig5h  # noqa: E402


def read(image, at):
    return _fig5h.first(image, "#008c00")
