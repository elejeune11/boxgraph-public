"""Fig. 4d: histogram of the c2st ranks for the eleven-component additive model, 'all' models (blue bars;
where the translucent purple '100 most likely' bars lie over them the overlap shows violet-grey), bin by bin.
x is the bin centre, calibrated on the ticks 0.0, 0.5, 1.0; y on the ticks 5, 10."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

BLUE = (75, 146, 195)
OVERLAP = (133, 112, 190)


def read(image, at):
    return L.read_hist(image, [5.0, 10.0], [0.0, 0.5, 1.0], [BLUE, OVERLAP], tol=18)
