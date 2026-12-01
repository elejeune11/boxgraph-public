"""Supplementary Fig. 11b: filopodium length by location (black circles); y calibrated on the two inner ticks (the 6 tick sits in the box corner)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_colour_markers(image, None, ["4", "2"], (0, 0, 0), tol=80, open_r=10, smin=38, smax=56)
