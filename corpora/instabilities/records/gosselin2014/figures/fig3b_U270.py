import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _figlib as F  # noqa: E402

COLOR_SPEED = 270  # mm/s, the dashed orange line of the legend


def read(image, at):
    return F.read_speed_curve(image, at, fig=3, panel=1, speed=COLOR_SPEED)
