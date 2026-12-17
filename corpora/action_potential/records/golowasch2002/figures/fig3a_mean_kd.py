"""Fig. 3A (p. 2): the red square (mean of the one-spike bursters): gmaxKd, at its gmaxNa. See _fig3a.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig3a as H  # noqa: E402


def read(image, at):
    return H.read_mean(image, 'x')
