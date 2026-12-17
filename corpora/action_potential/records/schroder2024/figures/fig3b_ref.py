"""Fig. 3b: red markers (reference posterior) of the 30 additive models, x = column 1..30 from the left
(the x tick marks below the axis). y is calibrated on the ticks 0.0, 0.2, 0.4, 0.6 of the left spine.
The red dotted line's squares are smaller than min_area and left out."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

RED = (214, 39, 40)


def read(image, at):
    return L.read_dots(image, [0.0, 0.2, 0.4, 0.6], RED, 30, tol=50, min_area=1000, what="red reference marker")
