"""Fig. 2e: MDA-MB-231 YAP nuclear/cytoplasmic ratio, box medians and whisker range."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_boxes(image, K.y_axis_left(image, ["4", "3", "2", "1", "0"]), min_len=40, pick=(1, 2), x_values=[0.5, 2.0, 9.6, 60.0])
