"""Fig. 5 E: cyan open squares (postbending), short lifetime means of t1 with SEM error bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [0, 0.5, 1.0, 1.5, 2.0, 2.5], 'colour': 'cyan', 'shape': 'square', 'size': 92, 'half': 58}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
