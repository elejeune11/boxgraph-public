"""Supplementary Fig. 5d: photoresponsive gel modulus against UV exposure, mean ± s.d."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0", "100", "200", "300", "400", "500"], ["15", "10", "5", "0"], ink=90, dmin=20, raster=True)
