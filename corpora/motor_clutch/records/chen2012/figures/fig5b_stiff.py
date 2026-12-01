"""Fig. 5 B: blue open squares (kmol > 0.5 pN/nm), long (>10 s) lifetime fractions (no error bars drawn)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30, 40], 'ylabels': [0, 0.1, 0.2, 0.3, 0.4], 'colour': 'blue', 'shape': 'square', 'size': 92, 'half': 58, 'bars': False}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
