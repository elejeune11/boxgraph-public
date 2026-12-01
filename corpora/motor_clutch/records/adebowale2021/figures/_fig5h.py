"""Fig. 5h: simulated MSD against delay time (log-log); one series, its shortest delay only.

The record compares the 1D simulation with the shortest delay time only (the
simulation the record can afford is 60 min long), so only the leftmost marker
of the series is returned.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

XLABELS = ["10", "100", "1000", "10000"]        # printed 10, 100, 1,000, 10,000
YLABELS = ["1000", "100", "10", "1", "0.1"]      # top to bottom


def first(image, color):
    pts = C.markers(image, color, XLABELS, YLABELS, xscale="log10", yscale="log10", open_px=4)
    return pts[:1]
