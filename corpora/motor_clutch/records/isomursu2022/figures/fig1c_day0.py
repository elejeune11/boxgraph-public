"""Fig. 1c: day-0 mean cell densities (red diamonds) with s.e.m. bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0", "25", "50", "75", "100"], ["200", "150", "100", "50", "0"], rgb=(230, 85, 85), rgb_tol=70, min_fill=0.45, legend=0.15)
