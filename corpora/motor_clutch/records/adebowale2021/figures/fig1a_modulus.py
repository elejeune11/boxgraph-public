"""Fig. 1a: Young's modulus (mean +- s.e.m.), open bars 0 fast (blue), 1 medium (orange), 2 slow (green)
IPNs and 3 the PA gel (red), log y."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _bars as B  # noqa: E402

YLABELS = ["10000", "1000", "100"]   # printed 10,000, 1,000, 100, top to bottom


def read(image, at):
    return B.open_bars(image, ["#0000ff", "#fa7d0a", "#117f03", "#ff0000"], YLABELS, tol=70)
