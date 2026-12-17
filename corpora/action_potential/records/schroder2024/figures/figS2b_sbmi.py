"""Fig. S2b: blue markers (SBMI posterior marginal, MoGr) of the six components; y ticks 0.0, 0.5, 1.0."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marg_dots as M  # noqa: E402


def read(image, at):
    return M.read_panel(image, "S2b", "blue")
