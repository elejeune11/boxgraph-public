"""Fig. 8B (p. 13): PRC 3 (filled down-triangles, middle curve of the lower segment). See _f8b.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _f8b as F  # noqa: E402


def read(image, at):
    return F.read_prc(image, at, 3)
