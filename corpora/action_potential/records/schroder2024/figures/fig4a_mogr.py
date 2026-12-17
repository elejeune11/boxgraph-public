"""Fig. 4a: the blue 'MoGr' series (KL to the reference posterior, mean and SD over 5 training runs)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fig4_series as F  # noqa: E402


def read(image, at):
    return F.read_panel(image, at, "fig4a", (31, 119, 180))
