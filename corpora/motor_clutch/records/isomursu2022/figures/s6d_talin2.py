"""Supplementary Fig. 6d: talin-2 levels, mean ± s.d."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_mean_lines(image, K.y_axis_left(image, ["4", "3", "2", "1", "0"]), min_len=40, ncat=2, x_values=[2, 3])
