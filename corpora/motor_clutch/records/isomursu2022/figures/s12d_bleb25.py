"""Supplementary Fig. 12d: 25 uM blebbistatin mean cell densities with s.e.m. bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0", "25", "50", "75", "100"], ["60", "40", "20", "0"], rgb=(230, 85, 85), rgb_tol=60, ink=90, dmin=20, raster=True)
