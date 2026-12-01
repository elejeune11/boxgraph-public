"""Fig. 4 K: cyan open circles, frequency of unbending in the position-clamp phase (Mn2+) versus force. The axes' ticks are short and partly hidden: the evenly spaced x ticks found are the first and last, matched to the labels 0 and 30 (a two-mark calibration, no misfit to check: the interval adds 2 px). The legend's sample markers (x 15-30 pN, y above 0.18) are excluded."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 30], 'ylabels': [0, 0.1, 0.2], 'colour': 'cyan', 'shape': 'circle', 'size': 66, 'half': 40, 'bars': False, 'exclude': [15, 30, 0.18, 0.25], 'tick_minlen': 3, 'add_origin': [False, True]}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
