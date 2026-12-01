"""Fig. 3 F: six bars, normalized stiffness with SEM: stretched 1 up (green), 2 down (magenta); thermal 3 up-before (blue), 4 up-after (yellow), 5 down-before (blue), 6 down-after (yellow)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 0.2, 0.4, 0.6, 0.8, 1.0], 'bar_w': 231}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
