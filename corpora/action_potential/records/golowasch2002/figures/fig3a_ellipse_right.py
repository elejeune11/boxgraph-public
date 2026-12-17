"""Fig. 3A (p. 2): the 1 SD ellipse: gmaxKd of its rightmost point. See _fig3a.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig3a as H  # noqa: E402


def read(image, at):
    return H.read_ellipse(image, 'right')
