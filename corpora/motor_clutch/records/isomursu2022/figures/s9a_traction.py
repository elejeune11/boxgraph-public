"""Supplementary Fig. 9a: simulated traction per module against substrate k."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0.1", "1", "10", "100", "1000"], ["800", "600", "400", "200", "0"], xscale="log10", ink=90, dmin=20, raster=True, rgb=(213, 215, 216), rgb_tol=20)
