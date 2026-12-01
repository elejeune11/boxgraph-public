"""Fig. S3 A: red open circles (initially bent), short ttot means with SEM, versus f0. Markers above 4.5 s are the legend's."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [0, 1, 2, 3, 4, 5], 'colour': 'red', 'shape': 'circle', 'size': 108, 'half': 62, 'ymax': 4.5}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
