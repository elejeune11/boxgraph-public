"""Fig. 4d: p-MLC2 intensity, mean ± s.d. per condition."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_mean_lines(image, K.y_axis_left(image, ["240", "160", "80", "0"]), min_len=120, ncat=2)
