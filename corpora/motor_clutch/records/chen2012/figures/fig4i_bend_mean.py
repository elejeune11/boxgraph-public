"""Fig. 4 I: red open squares with SEM, mean switching time of the red (bending, by its values) series versus force. Ticks found: x 0, 10, 20; y 0 to 0.6. The legend's markers are excluded."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20], 'ylabels': [0, 0.2, 0.4, 0.6], 'colour': 'red', 'shape': 'square', 'size': 66, 'half': 40, 'exclude': [5, 15, 0.6, 0.85]}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
