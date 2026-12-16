"""Fig. 8E (p. 13): the black histogram: number of bursters by their minimum phase response. See _hist.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist as H  # noqa: E402


def read(image, at):
    return H.read_heights(image, at, xmajor=[-1.0, -0.5, 0.0, 0.5, 1.0], xstep=0.1, ymajor=[50000, 40000, 30000, 20000, 10000, 0], ystep=-10000, stroke=False, hi_gray=60, what='black fill')
