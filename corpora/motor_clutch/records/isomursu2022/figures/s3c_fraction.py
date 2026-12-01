"""Supplementary Fig. 3c: % of cells per region at the beginning and end (bars, no error bars)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_bars(image, ["40", "30", "20", "10", "0"], min_len=120)
