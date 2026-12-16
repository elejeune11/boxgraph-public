"""Fig. 8D (p. 13): the black histogram: number of bursters by neutral phase, read at the centres of 0.01-wide steps. See _hist.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist as H  # noqa: E402


def read(image, at):
    return H.read_heights(image, at, xmajor=[0, 0.2, 0.4, 0.6, 0.8, 1.0], xstep=0.1, ymajor=[50000, 40000, 30000, 20000, 10000, 0], ystep=-10000, stroke=False)
