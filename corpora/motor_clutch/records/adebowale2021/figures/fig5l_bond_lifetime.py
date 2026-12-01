"""Fig. 5l: simulated bond lifetime (purple circles, mean +- s.e.m.) against tau_s (log x)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common as C  # noqa: E402

XLABELS = ["0.1", "1", "10", "100", "1000", "10000"]   # printed 0.1, 1, 10, 100, 1,000, 10,000
YLABELS = ["9.0", "8.0", "7.0"]                          # top to bottom


def read(image, at):
    return C.markers_with_bars(image, "#982898", XLABELS, YLABELS, xscale="log10", tol=70)
