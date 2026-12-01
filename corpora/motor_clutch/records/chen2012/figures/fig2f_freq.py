"""Fig. 2 F: 17 bars of up (black) and down (open) frequencies with binomial SEM, left to right: ICAM-1 CaMg up/down, Mn up/down, Mn+KIM185 up/down, CaMg+XVA up/down; TS1/22 CaMg up/down, Mn up/down; KIM185 CaMg up/down, Mn up (down N.D.); KIM127 Mn up/down."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 0.05, 0.1, 0.15, 0.2], 'bar_w': 168, 'ymajor': True}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
