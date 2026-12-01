"""Fig. 5d: total FA area, mean ± s.d. per condition."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_mean_lines(image, K.y_axis_left(image, ["12", "10", "8", "6", "4", "2", "0"]), min_len=120, ncat=2)
