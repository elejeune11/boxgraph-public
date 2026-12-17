"""Fig. S4a: the orange 'categorical' series (posterior predictive RMSE, 11-component additive model)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig4_series as F  # noqa: E402


def read(image, at):
    return F.read_panel(image, at, "figS4a", (255, 127, 14))
