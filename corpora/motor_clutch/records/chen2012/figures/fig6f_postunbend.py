"""Fig. 6 F: cyan open down-triangles, calculated mean lifetime of postunbending bonds versus force (major ticks, as fig6f_soft)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 5, 10, 15, 20], 'ylabels': [1, 2, 3, 4], 'ymajor': True, 'add_origin': [False, False], 'colour': 'cyan', 'shape': 'tri_down', 'size': 96, 'half': 50, 'bars': False, 'inside_max': 0.6}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
