"""Supplementary Fig. 9c: % of simulated cells on soft regions of the 0.3-3 pN/nm pattern."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_line(image, ["0", "6", "12", "18"], ["70", "60", "50", "40", "30"], at, (75, 105, 180), tol=50, raster=True)
