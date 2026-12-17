"""Fig. 4b: the red 'gt-samples' line (RMSE between xo and samples from the ground-truth model and parameters,
the lower bound), read where no marker covers it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig4_series as F  # noqa: E402


def read(image, at):
    return F.read_line(image, at, "fig4b", (214, 39, 40))
