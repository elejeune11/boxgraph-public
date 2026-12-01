"""Fig. 4f: DMSO mean normalized cell densities (diamonds) with s.e.m. bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0", "25", "50", "75", "100"], ["100", "75", "50", "25", "0"], rgb=(100, 110, 175), rgb_tol=60, min_fill=0.45, legend=0.2, partial=True, others=True)
