"""Fig. 6 H: two bars of reduced chi-squared with SEM: 1 three-state (open), 2 two-state (grey)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 0.04, 0.08, 0.12], 'bar_w': 600}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
