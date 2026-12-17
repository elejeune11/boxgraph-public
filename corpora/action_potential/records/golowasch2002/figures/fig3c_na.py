"""Fig. 3C left (p. 2): number of one-spike bursters per 50 mS/cm2 bin of gmaxNa, at the bin centres. See _hist.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist as H  # noqa: E402


def read(image, at):
    return H.read(image, at, [25, 20, 15, 10, 5, 0], [0, 200, 400, 600, 800])
