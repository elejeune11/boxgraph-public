"""Fig. S4b: the red 'gt-samples' line (RMSE between xo and resamples from the ground-truth model and
parameters, 20-component additive model)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig4_series as F  # noqa: E402


def read(image, at):
    return F.read_line(image, at, "figS4b", (214, 39, 40))
