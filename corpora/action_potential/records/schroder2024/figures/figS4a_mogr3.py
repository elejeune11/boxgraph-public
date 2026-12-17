"""Fig. S4a: the dark blue 'MoGr 3' series (posterior predictive RMSE, 11-component additive model);
solid blue markers, translucent blue line and bars. Where the MoGr 6 / MoGr 12 markers lie over it, the
marker is centred from its free edge."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig4_series as F  # noqa: E402


def read(image, at):
    return F.read_panel(image, at, "figS4a", [(31, 119, 180), (75, 146, 195)], tol=25)
