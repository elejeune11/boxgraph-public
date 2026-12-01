"""Supplementary Fig. 3b (R4-R6): the 2 pN series (orange-red open circles with SEM error bars); see _si3."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _si3  # noqa: E402


def read(image, at):
    return _si3.read(image, "b", "2")
