"""Fig. 1c: measured stress relaxation half time t1/2 (mean +- s.e.m.), bars 0 fast (blue),
1 medium (orange), 2 slow (green), log y.  The elastic gel has no bar (printed as infinity)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

YLABELS = ["10000", "1000", "100", "10"]   # printed 10,000, 1,000, 100, 10, top to bottom


def read(image, at):
    return C.open_bars(image, ["#0000ff", "#fa7d0a", "#117f03"], YLABELS, tol=70)
