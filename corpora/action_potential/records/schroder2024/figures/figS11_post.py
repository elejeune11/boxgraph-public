"""Fig. S11 a2 / b2: blue markers (SBMI model posterior) of the three Hodgkin-Huxley models, x = column 1..3
from the left as drawn by the binary image below the axis: (Il, K, Km, Na, Noise), (Il, K, Km, Na, CaL, Noise),
(Il, K, Na, Noise). y is calibrated on the ticks 0.0, 0.5, 1.0 of the left spine. Used for both panels."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sbmi_lib as L  # noqa: E402

BLUE = (75, 146, 195)


def read(image, at):
    return L.read_dots(image, [0.0, 0.5, 1.0], BLUE, 3, tol=30, what="blue posterior marker")
