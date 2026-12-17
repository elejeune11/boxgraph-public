"""Fig. S4b: the blue 'MoGr 3' series (posterior predictive RMSE, 20-component additive model); solid blue
markers, translucent blue line and bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig4_series as F  # noqa: E402


def read(image, at):
    return F.read_panel(image, at, "figS4b", [(31, 119, 180), (75, 146, 195)], tol=25)
