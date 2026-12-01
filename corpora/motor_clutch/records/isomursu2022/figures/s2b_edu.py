"""Supplementary Fig. 2b: EdU incorporation, mean lines (no error bars drawn)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_flat_lines(image, K.y_axis_left(image, ["75", "50", "25", "0"]), min_len=80, max_len=260, ncat=3)
