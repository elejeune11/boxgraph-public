"""Fig. 3b: blue markers (SBMI model posterior) of the 30 additive models, x = column 1..30 from the left
(the x tick marks below the axis). y is calibrated on the ticks 0.0, 0.2, 0.4, 0.6 of the left spine.
Blue markers sit right of each tick, partly covered on the left by the red ones (full height kept)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

BLUE = (31, 119, 180)


def read(image, at):
    return L.read_dots(image, [0.0, 0.2, 0.4, 0.6], BLUE, 30, tol=40, min_area=1000, what="blue SBMI marker")
