"""Fig. 3f: % of simulated cells on the stiff regions over time (dark grey line)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_line(image, ["0", "6", "12", "18"], ["60", "55", "50", "45", "40"], at, (85, 85, 85), tol=25)
