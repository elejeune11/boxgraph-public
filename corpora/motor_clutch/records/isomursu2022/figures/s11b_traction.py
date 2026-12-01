"""Supplementary Fig. 11b: filopodium traction by location (black circles); y calibrated on 50 and 25 (the 0 tick sits in the box corner)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_colour_markers(image, None, ["50", "25"], (0, 0, 0), tol=80, open_r=10, smin=38, smax=56)
