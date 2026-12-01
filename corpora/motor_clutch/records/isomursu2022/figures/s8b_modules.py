"""Supplementary Fig. 8b: traction per module by substrate region, box medians and whisker range."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_boxes(image, K.y_axis_left(image, ["2000", "1500", "1000", "500", "0"], ink=70), min_len=40, ink=70)
