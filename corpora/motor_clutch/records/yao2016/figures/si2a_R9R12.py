"""Supplementary Fig. 2a, R9-R12 subpanel: see _si2."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _si2  # noqa: E402


def read(image, at):
    return _si2.read(image, "a", "R9R12")
