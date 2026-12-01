"""Fig. 4 J: red open squares with SEM, mean time to switch of the red (bending) series versus force. The short ticks found: x every 2.5 pN from 0 to 22.5 (major and minor), y 0 to 1.5 every 0.5. The legend's markers are excluded."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 2.5, 5, 7.5, 10, 12.5, 15, 17.5, 20, 22.5], 'ylabels': [0, 0.5, 1.0, 1.5], 'colour': 'red', 'shape': 'square', 'size': 66, 'half': 40, 'exclude': [5, 12, 2.6, 3.5], 'tick_minlen': 3}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
