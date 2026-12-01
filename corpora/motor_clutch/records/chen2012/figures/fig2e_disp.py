"""Fig. 2 E: six bars, means +- SEM of up and down displacements: 1-3 up (K562 open, PMN hatched, Jurkat black), 4-6 down (same order)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 5, 10, 15, 20], 'bar_w': 228, 'ymajor': True}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
