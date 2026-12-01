"""Fig. 6 G: cyan open up-triangles, calculated mean lifetime of postbending bonds versus force (major ticks, as fig6g_stiff)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20, 30], 'ylabels': [10, 20, 30, 40], 'ymajor': True, 'add_origin': [False, False], 'colour': 'cyan', 'shape': 'tri_up', 'size': 90, 'half': 50, 'bars': False, 'inside_max': 0.6}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
