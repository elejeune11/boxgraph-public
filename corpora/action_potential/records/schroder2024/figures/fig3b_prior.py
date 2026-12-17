"""Fig. 3b (and Fig. S1b): grey markers (empirical model prior) of the 30 additive models, x = column 1..30
from the left (the x tick marks below the axis; the binary image below gives each column's components).
y is calibrated on the ticks 0.0, 0.2, 0.4, 0.6 of the left spine. Grey markers partly covered by the
posterior markers drawn over them are centred from their whole top cap."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

GREY = (127, 127, 127)


def read(image, at):
    return L.read_dots(image, [0.0, 0.2, 0.4, 0.6], GREY, 30, tol=30, min_area=100, what="grey prior marker",
                       hidden_ok_rgb=(214, 39, 40))
