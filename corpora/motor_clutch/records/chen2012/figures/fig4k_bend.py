"""Fig. 4 K: red open squares, frequency of bending versus force. Calibration as fig4k_unbend. The legend's sample markers (x 15-30 pN, y above 0.18) are excluded."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 30], 'ylabels': [0, 0.1, 0.2], 'colour': 'red', 'shape': 'square', 'size': 60, 'half': 38, 'bars': False, 'exclude': [15, 30, 0.18, 0.25], 'tick_minlen': 3, 'add_origin': [False, True]}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
