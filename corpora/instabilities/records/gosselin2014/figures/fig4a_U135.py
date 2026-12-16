import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _figlib as F  # noqa: E402

COLOR_SPEED = 135  # mm/s, the long-dashed light blue line of the legend


def read(image, at):
    return F.read_speed_curve(image, at, fig=4, panel=0, speed=COLOR_SPEED)
