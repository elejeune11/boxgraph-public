"""Fig. 3 C: three open bars, relative stiffness (thermal method) with SEM: 1 Ca2+Mg2+, 2 Mn2+, 3 Mn2+ + XVA143."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'ylabels': [0, 0.2, 0.4, 0.6, 0.8, 1.0], 'bar_w': 390}


def read(image, at):
    return _c12p.bars(image, at, **CONFIG)
