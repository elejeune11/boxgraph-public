"""Fig. 3c: simulated traction per module against substrate k (log axis), the open grey markers with their s.e.m. bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402

XLABELS = ["0.1", "1", "10", "100", "1000"]
YLABELS = ["800", "600", "400", "200", "0"]   # top to bottom


def read(image, at):
    return K.read_ring_markers(image, XLABELS, YLABELS, xscale="log10")
