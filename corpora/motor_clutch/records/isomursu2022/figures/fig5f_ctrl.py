"""Fig. 5f: siCTRL total traction force (orange circles) with s.e.m. bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0", "5", "10", "15", "20", "25"], ["300", "200", "100", "0"], rgb=(250, 175, 65), rgb_tol=60, partial=True, others=True)
