"""Fig. 5j: siTLN1+2 mean normalized cell densities (light blue circles) with s.e.m. bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0", "25", "50", "75", "100"], ["100", "75", "50", "25", "0"], rgb=(200, 220, 240), rgb_tol=40, legend=0.15, others=True, dmin=70)
