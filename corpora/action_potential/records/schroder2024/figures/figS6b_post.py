"""Fig. S6b: blue markers (SBMI model posterior) of the four DDM models, x = column 1..4 from the left as
drawn by the binary image below the axis: (dl, bexp, ndt), (dc, bc, ndt), (dc, bexp, ndt), (dl, bc, ndt).
y is calibrated on the ticks 0.0, 0.5, 1.0 of the left spine."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

BLUE = (75, 146, 195)


def read(image, at):
    return L.read_dots(image, [0.0, 0.5, 1.0], BLUE, 4, tol=30, what="blue posterior marker")
