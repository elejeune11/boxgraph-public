"""Fig. S4a: the red 'gt-samples' line (RMSE between xo and resamples from the ground-truth model and
parameters, 11-component additive model), read where no marker covers it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig4_series as F  # noqa: E402


def read(image, at):
    return F.read_line(image, at, "figS4a", (214, 39, 40))
