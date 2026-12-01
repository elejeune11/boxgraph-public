"""Fig. 1c: day-2 mean cell densities (blue circles) with s.e.m. bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0", "25", "50", "75", "100"], ["200", "150", "100", "50", "0"], rgb=(100, 110, 175), rgb_tol=60, legend=0.15)
