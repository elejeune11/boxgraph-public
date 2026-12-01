"""Fig. 5 F: orange open circles (postunbending), long-lifetime fractions of t1 with SEM error bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [0, 0.2, 0.4, 0.6, 0.8], 'colour': 'orange', 'shape': 'circle', 'size': 103, 'half': 60}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
