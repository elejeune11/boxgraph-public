"""Fig. 2b: unfolding-force histogram of wild-type R1-R3 at 5 pN/s, the count of each 1 pN bin."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig2  # noqa: E402


def read(image, at):
    return _fig2.read_panel(image, at, "b", [0.0, 50.0, 100.0])
