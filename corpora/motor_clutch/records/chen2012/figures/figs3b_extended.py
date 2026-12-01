"""Fig. S3 B: blue open squares (initially extended), long ttot fractions with SEM, versus f0. Markers above 0.42 are the legend's."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [0, 0.1, 0.2, 0.3, 0.4, 0.5], 'colour': 'blue', 'shape': 'square', 'size': 112, 'half': 62, 'ymax': 0.42, 'inside_max': 0.6}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
