"""Fig. 3C right (p. 2): number of one-spike bursters per 12.5 mS/cm2 bin of gmaxKd, at the bin centres. See _hist.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _hist as H  # noqa: E402


def read(image, at):
    return H.read(image, at, [75, 60, 45, 30, 15, 0], [0, 50, 100, 150, 200])
