"""Supplementary Fig. 12d: 5 uM blebbistatin mean cell densities with s.e.m. bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0", "25", "50", "75", "100"], ["90", "60", "30", "0"], rgb=(250, 210, 0), rgb_tol=70, ink=90, dmin=20, raster=True)
