"""Fig. 3 B: grey histogram bins of stiffness, Mn2+ (n = 333); x is each bin's centre."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 0.04, 0.08, 0.12], 'xlabels': [0, 1, 2, 3], 'bar_w': 28}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
