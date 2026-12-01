"""Fig. 5 C: green open squares (initially extended), total-lifetime short means with SEM error bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [0, 1, 2, 3, 4, 5], 'colour': 'green', 'shape': 'square', 'size': 92, 'half': 58}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
