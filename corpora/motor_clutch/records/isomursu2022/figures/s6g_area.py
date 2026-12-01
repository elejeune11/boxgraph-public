"""Supplementary Fig. 6g: cell spread area, mean ± s.d."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_mean_lines(image, K.y_axis_left(image, ["3000", "2000", "1000", "0"]), min_len=90, ncat=4)
