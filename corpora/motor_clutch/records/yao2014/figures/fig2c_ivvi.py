"""Fig. 2c: unfolding-force histogram of the R1-R3 IVVI mutant at 5 pN/s, the count of each 1 pN bin."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _fig2  # noqa: E402


def read(image, at):
    return _fig2.read_panel(image, at, "c", [0.0, 50.0])
