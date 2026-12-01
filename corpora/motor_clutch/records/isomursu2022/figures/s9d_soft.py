"""Supplementary Fig. 9d: % of simulated cells on soft regions of the 100-300 pN/nm pattern."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_line(image, ["0", "6", "12", "18"], ["60", "55", "50", "45", "40"], at, (75, 105, 180), tol=50, raster=True)
