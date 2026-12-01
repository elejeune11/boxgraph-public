"""Fig. S1 C: three grey bars of tether force with SEM: 1 PMN, 2 Jurkat, 3 K562."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 10, 20, 30, 40, 50], 'bar_w': 300, 'ink': 'nonwhite'}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
