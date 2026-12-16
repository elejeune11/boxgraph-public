"""Fig. 8C (p. 13): the bars: number of regular bursters by % of the period where input causes delay, bins of 10%. See _hist.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist as H  # noqa: E402


def read(image, at):
    return H.read_heights(image, at, xmajor=[0, 20, 40, 60, 80, 100], xstep=10, ymajor=[300000, 200000, 100000, 0], ystep=-50000, half=20, stroke=True, what='bar')
