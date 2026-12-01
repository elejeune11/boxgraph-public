"""Fig. 2 B: grey histogram of up displacements, drawn sideways (bars grow leftward from the right axis); read turned a quarter clockwise; x is each bin's centre in nm, y the number of events."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 30, 60, 90], 'xlabels': [0, 10, 20, 30, 40], 'bar_w': 140, 'rotate': True}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
