"""Fig. 9B (p. 14): the black dots, PRC of 3 synaptically isolated PD neurons (measured). See _f9b.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _f9b as F  # noqa: E402


def read(image, at):
    return F.read_dots(image)
