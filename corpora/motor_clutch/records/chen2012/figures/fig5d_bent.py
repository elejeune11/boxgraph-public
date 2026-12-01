"""Fig. 5 D: magenta open circles (initially bent), long-lifetime fractions with SEM error bars."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [0, 0.1, 0.2, 0.3, 0.4], 'colour': 'magenta', 'shape': 'circle', 'size': 103, 'half': 60, 'sep': 0.9, 'max_open': 0}  # two circles overlap near 2-4 pN; caps on the axis make a weaker open ring


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
