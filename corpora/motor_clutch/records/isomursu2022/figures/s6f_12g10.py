"""Supplementary Fig. 6f: active beta1-integrin intensity, mean ± s.d."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_mean_lines(image, K.y_axis_left(image, ["300", "200", "100", "0"]), min_len=90, ncat=4)
