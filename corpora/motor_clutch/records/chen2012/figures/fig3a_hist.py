"""Fig. 3 A: grey histogram bins of stiffness, Ca2+Mg2+ (n = 418); x is each bin's centre."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 0.1, 0.2, 0.3], 'xlabels': [0, 1, 2, 3], 'bar_w': 56}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
