"""Supplementary Fig. 3c (R7-R8): the 4 pN series (purple open circles with SEM error bars); see _si3."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _si3  # noqa: E402


def read(image, at):
    return _si3.read(image, "c", "4")
