"""Supplementary Fig. 7b: finite element effective spring constant (red diamonds); no error bars (a computation)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["-10", "-5", "0", "5", "10"], ["20", "15", "10", "5", "0"], rgb=(235, 85, 90), rgb_tol=60, ink=90, dmin=20, min_fill=0.45, legend_box=(0, 0, 0.35, 0.3), raster=True, bars=False)
