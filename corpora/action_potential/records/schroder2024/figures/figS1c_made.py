"""Fig. S1c: blue markers (SBMI posterior marginal, MADE) of the six components; y ticks 0.00-1.00."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marg_dots as M  # noqa: E402


def read(image, at):
    return M.read_panel(image, "S1c", "blue")
