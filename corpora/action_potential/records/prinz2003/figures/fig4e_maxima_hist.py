"""Fig. 4E (p. 7): the black histogram (maxima > 0 mV): number of regular bursters by voltage maxima per period (log scale). See _hist.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist as H  # noqa: E402


def read(image, at):
    return H.read_heights(image, at, xmajor=[0, 100, 200, 300, 400, 500], xstep=50, ymajor=[100000, 10000, 1000, 100, 10, 1], ystep=0, yscale='log10', hi_gray=60, stroke=False, half=1, xside=1, what='black fill')
