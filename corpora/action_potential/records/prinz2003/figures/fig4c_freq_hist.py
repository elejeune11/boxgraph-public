"""Fig. 4C (p. 7): the black histogram: number of spiking neurons by spike frequency, at 1-Hz steps. See _hist.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist as H  # noqa: E402


def read(image, at):
    return H.read_heights(image, at, xmajor=[0, 50, 100], xstep=10, ymajor=[20000, 10000], ystep=-1000, half=2, stroke=False)
