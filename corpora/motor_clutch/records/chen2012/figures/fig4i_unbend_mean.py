"""Fig. 4 I: cyan open circles with SEM, mean switching time of the cyan (unbending) series versus force. Calibration as fig4i_bend_mean. The legend's markers are excluded."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _c12p  # noqa: E402

CONFIG = {'xlabels': [0, 10, 20], 'ylabels': [0, 0.2, 0.4, 0.6], 'colour': 'cyan', 'shape': 'circle', 'size': 66, 'half': 40, 'exclude': [5, 15, 0.6, 0.85]}


def read(image, at):
    return _c12p.panel(image, at, **CONFIG)
