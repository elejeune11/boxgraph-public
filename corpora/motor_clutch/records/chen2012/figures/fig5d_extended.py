"""Fig. 5 D: green open squares (initially extended), long-lifetime fractions with SEM error bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [0, 0.1, 0.2, 0.3, 0.4], 'colour': 'green', 'shape': 'square', 'size': 92, 'half': 58}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
