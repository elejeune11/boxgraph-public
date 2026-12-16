"""Fig. 4B (p. 7): the black histogram: number of silent neurons by resting potential (log scale), at 1-mV steps. See _hist.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist as H  # noqa: E402


def read(image, at):
    return H.read_heights(image, at, xmajor=[-100, -50, 0, 50, 100, 150], xstep=10, ymajor=[100000, 10000, 1000, 100, 10, 1], ystep=0, yscale='log10', hi_gray=80, stroke=False)
