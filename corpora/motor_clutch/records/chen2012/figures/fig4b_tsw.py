"""Fig. 4 B: eight bars of switching time, unbending 1-4 then bending 5-8, each group CaMg mean (open cyan), CaMg expected (filled cyan), Mn mean (open red), Mn expected (filled red)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 0.2, 0.4, 0.6], 'bar_w': 160, 'ink': 'nonwhite', 'tick_minlen': 3}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
