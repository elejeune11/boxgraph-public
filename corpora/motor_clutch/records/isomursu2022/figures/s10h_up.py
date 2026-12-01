"""Supplementary Fig. 10h: filopodium elongation rate, motors pulling up-gradient (red squares)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_colour_markers(image, ["90", "100", "110", "120", "130"], ["10", "0", "-10", "-20", "-30"], (230, 35, 45), tol=80, open_r=8, smin=28)
