"""Fig. 4d: histogram of the c2st ranks for the eleven-component additive model, '100 most likely' models
(translucent purple bars; where they lie over the blue 'all' bars the overlap shows violet-grey), bin by bin.
x is the bin centre, calibrated on the ticks 0.0, 0.5, 1.0; y on the ticks 5, 10."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

PURPLE = (169, 133, 202)
OVERLAP = (133, 112, 190)


def read(image, at):
    return L.read_hist(image, [5.0, 10.0], [0.0, 0.5, 1.0], [PURPLE, OVERLAP], tol=18)
