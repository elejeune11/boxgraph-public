"""Fig. 1g: change in relative cell density, mean ± 95% CI per region (broken y axis: the lower segment's four ticks)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_mean_lines(image, K.y_axis_left(image, ["200", "100", "0", "-100"], which="last"), min_len=200, ncat=3)
