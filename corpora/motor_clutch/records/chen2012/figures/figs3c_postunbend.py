"""Fig. S3 C: red open circles (postunbending), short t1 means with SEM, versus f0. Markers above 2.0 s are the legend's."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [1.0, 1.5, 2.0, 2.5], 'colour': 'red', 'shape': 'circle', 'size': 108, 'half': 62, 'ymax': 2.0}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
